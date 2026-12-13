"""
T10b-4c: VIX 관측 한 건을 `trader` 가 받아 판단에 싣는다.

판정(`entry_filters.vix_block`)과 설정 연결은 test_entry_filters.py·test_vix_filter_wiring.py 가, 조회(`vix_feed`)는
test_vix_feed.py 가 증명한다. 여기서는 **연결**만 증명한다.
  - `_run_cycle` 은 `vix_source(now)` 를 판단 **전에** 한 번 부르고, 받은 관측을 `decide()` 의 params(`vix_observation`)에 싣는다
  - 조회 함수가 예외를 내거나 `None` 을 주면 신규 매수만 보류하고 **손절은 나간다**. 예외 본문은 로그에 남지 않는다
  - 매수가 이미 막혀 있으면(킬스위치·손실 한도) 조회하지 않는다
  - 조회 함수를 안 넘겼는데 설정이 켜져 있으면 매수를 보류한다(배선이 빠진 상태가 조용히 통과하지 않는다)
  - `_make_vix_source` 는 설정이 꺼져 있으면 `None`(조회 자체를 안 함), 켜져 있으면 `vix_feed.fetch_latest_vix` 를 부른다
  - `run_domestic_cycle` 만 조회 함수를 넘긴다
대조군(`test_an_acceptable_observation_still_buys`·`..._stop_loss_...`)은 시나리오 자체가 매수·매도를 내는지 보여 준다.
실제 API·알림·네트워크는 쓰지 않는다. `main.py` 도 실행하지 않는다.
"""
import ast
import logging
from datetime import timedelta
from pathlib import Path

import pytest

import config
import db
import entry_filters
import reconcile
import state
import strategy
import trader
import vix_feed

ROOT = Path(__file__).resolve().parent.parent
SYMBOL, MARKET = "379800", "domestic"
OBS = entry_filters.VixObservation

# 매수 신호가 나오는 확정 종가 시계열 (RSI ≤ 30 AND 종가 ≤ BB 하단) — test_loss_guard_wiring.py 와 같다.
_BUY_CLOSES = [100 + i * 0.5 for i in range(29)] + [95.0]


@pytest.fixture
def conn(tmp_path):
    c = db.open_db(tmp_path / "bot.db")
    yield c
    c.close()


@pytest.fixture
def bot(conn):
    st = state.reset_bot_state(conn)
    yield st
    state.reset_bot_state(None)


@pytest.fixture
def notes(monkeypatch):
    calls = []
    monkeypatch.setattr(reconcile.notifier, "notify",
                        lambda level, title, message="": calls.append((level, title, message)) or True)
    return calls


@pytest.fixture
def vix_on(monkeypatch):
    """VIX 필터를 켠다(상한 25, 허용 나이 3일). 이벤트·AI 필터는 끈다 — `.env` 값에 의존하지 않게."""
    monkeypatch.setattr(config, "VIX_FILTER_ENABLED", True)
    monkeypatch.setattr(config, "VIX_ENTRY_MAX", "25")
    monkeypatch.setattr(config, "VIX_MAX_AGE_DAYS", "3")
    monkeypatch.setattr(config, "EVENT_FILTER_ENABLED", False)
    monkeypatch.setattr(config, "AI_FILTER_ENABLED", False)


def _obs(value=18.4, days_ago=2):
    """관측일이 지금(KST) 기준 `days_ago` 일 전인 VIX 한 건."""
    return OBS(db.now_kst().date() - timedelta(days=days_ago), value)


def _balance(qty=0.0, avg=0.0, profit=0.0, total=1_000_000.0, cash=1_000_000.0):
    return {"quantity": qty, "avg_price": avg, "profit_rate": profit,
            "total_asset_krw": total, "cash_krw": cash}


def _buy_setup(monkeypatch, confirmed_bars):
    """매수 신호가 나오는 상태(test_loss_guard_wiring.py 와 같은 전제)."""
    monkeypatch.setattr(config, "USE_INDICATORS", True)
    confirmed_bars(SYMBOL, _BUY_CLOSES)


def _stop_loss_setup(conn):
    """보유 3주가 -10% — 손절이 나가야 하는 상태."""
    db.upsert_position(conn, SYMBOL, MARKET, qty=3.0, avg_price=100.0, status="OPEN")
    return _balance(qty=3.0, avg=100.0, profit=-10.0)


def _run(conn, monkeypatch, *, balance, price=23_220.0, vix_source=None):
    """국내 1사이클(주문은 실제로 나가지 않는다). 나간 주문 [(방향, 수량), ...] 을 돌려준다."""
    monkeypatch.setattr(trader, "_state_conn", lambda: conn)
    submitted = []
    trader._run_cycle(
        "국내", SYMBOL, balance, price, 0, lambda p: f"{p:,.0f}원",
        sell_fn=None, buy_fn=None, market=MARKET,
        submit_buy=lambda qty, p: submitted.append(("BUY", qty)),
        submit_sell=lambda reason, qty: submitted.append(("SELL", qty)),
        status_fn=None, cancel_fn=None,
        params={"capital_cap_krw": 0},
        vix_source=vix_source,
    )
    return submitted


def _spy_decide(monkeypatch, log=None):
    """strategy.decide 를 그대로 부르되, 판단에 넘어간 params 와 결정을 기록한다."""
    real = strategy.decide
    seen = []

    def spy(*args, **kwargs):
        if log is not None:
            log.append("decide")
        decision = real(*args, **kwargs)
        seen.append((args[3], decision))
        return decision

    monkeypatch.setattr(strategy, "decide", spy)
    return seen


class _Source:
    """조회 함수 대역: 호출 시각을 기록하고, 정해 둔 값을 돌려주거나 예외를 던진다."""

    def __init__(self, result=None, error=None, log=None):
        self.calls = []
        self._result = result
        self._error = error
        self._log = log

    def __call__(self, now):
        self.calls.append(now)
        if self._log is not None:
            self._log.append("source")
        if self._error is not None:
            raise self._error
        return self._result


def _sides(submitted):
    return [side for side, _ in submitted]


# ── _run_cycle: 관측을 판단에 싣는다 ──────────────────────

def test_an_acceptable_observation_still_buys(conn, bot, vix_on, monkeypatch, confirmed_bars):
    """대조군: 켜져 있고 관측이 괜찮으면 이 시나리오는 실제로 산다."""
    _buy_setup(monkeypatch, confirmed_bars)
    assert _sides(_run(conn, monkeypatch, balance=_balance(), vix_source=_Source(result=_obs()))) == ["BUY"]


def test_a_vix_above_the_limit_holds_the_buy(conn, bot, vix_on, monkeypatch, confirmed_bars):
    _buy_setup(monkeypatch, confirmed_bars)
    seen = _spy_decide(monkeypatch)
    submitted = _run(conn, monkeypatch, balance=_balance(), vix_source=_Source(result=_obs(value=40.0)))
    assert submitted == []
    assert [d.reason for _, d in seen] == [trader.models.HOLD_VIX_FILTER]


def test_a_source_returning_none_holds_the_buy(conn, bot, vix_on, monkeypatch, confirmed_bars):
    _buy_setup(monkeypatch, confirmed_bars)
    seen = _spy_decide(monkeypatch)
    assert _run(conn, monkeypatch, balance=_balance(), vix_source=_Source(result=None)) == []
    assert [d.reason for _, d in seen] == [trader.models.HOLD_VIX_UNAVAILABLE]


def test_a_stale_observation_holds_the_buy(conn, bot, vix_on, monkeypatch, confirmed_bars):
    _buy_setup(monkeypatch, confirmed_bars)
    seen = _spy_decide(monkeypatch)
    assert _run(conn, monkeypatch, balance=_balance(), vix_source=_Source(result=_obs(days_ago=4))) == []
    assert [d.reason for _, d in seen] == [trader.models.HOLD_VIX_UNAVAILABLE]


def test_a_failing_source_holds_the_buy_without_leaking_its_text(
        conn, bot, vix_on, monkeypatch, confirmed_bars, caplog):
    _buy_setup(monkeypatch, confirmed_bars)
    seen = _spy_decide(monkeypatch)
    secret = "SECRET-TOKEN-123"
    with caplog.at_level(logging.ERROR, logger="bot"):
        submitted = _run(conn, monkeypatch, balance=_balance(), vix_source=_Source(error=RuntimeError(secret)))
    assert submitted == []
    assert [d.reason for _, d in seen] == [trader.models.HOLD_VIX_UNAVAILABLE]
    assert "RuntimeError" in caplog.text
    assert secret not in caplog.text


def test_an_enabled_filter_without_a_source_holds_the_buy(conn, bot, vix_on, monkeypatch, confirmed_bars):
    """배선이 빠진 상태(조회 함수가 안 넘어옴)가 조용히 통과하지 않는다."""
    _buy_setup(monkeypatch, confirmed_bars)
    seen = _spy_decide(monkeypatch)
    assert _run(conn, monkeypatch, balance=_balance(), vix_source=None) == []
    assert [d.reason for _, d in seen] == [trader.models.HOLD_VIX_UNAVAILABLE]


def test_the_observation_reaches_decide_unchanged(conn, bot, vix_on, monkeypatch, confirmed_bars):
    _buy_setup(monkeypatch, confirmed_bars)
    seen = _spy_decide(monkeypatch)
    obs = _obs()
    _run(conn, monkeypatch, balance=_balance(), vix_source=_Source(result=obs))
    assert seen[0][0]["vix_observation"] is obs


def test_the_source_runs_once_before_the_decision_with_a_tz_aware_now(conn, bot, vix_on, monkeypatch, confirmed_bars):
    _buy_setup(monkeypatch, confirmed_bars)
    order = []
    _spy_decide(monkeypatch, log=order)
    source = _Source(result=_obs(), log=order)
    _run(conn, monkeypatch, balance=_balance(), vix_source=source)
    assert order == ["source", "decide"]
    assert len(source.calls) == 1
    assert source.calls[0].tzinfo is not None


def test_the_source_is_not_called_while_entries_are_blocked(
        conn, bot, notes, vix_on, monkeypatch, confirmed_bars):
    _buy_setup(monkeypatch, confirmed_bars)
    reconcile.halt_trading(conn, "[손실 한도] 테스트", "RISK", details={"reasons": ["DRAWDOWN"]})
    source = _Source(result=_obs())
    assert _run(conn, monkeypatch, balance=_balance(), vix_source=source) == []
    assert source.calls == []


def test_a_disabled_filter_ignores_the_observation(conn, bot, monkeypatch, confirmed_bars):
    monkeypatch.setattr(config, "VIX_FILTER_ENABLED", False)
    monkeypatch.setattr(config, "EVENT_FILTER_ENABLED", False)
    monkeypatch.setattr(config, "AI_FILTER_ENABLED", False)
    _buy_setup(monkeypatch, confirmed_bars)
    assert _sides(_run(conn, monkeypatch, balance=_balance(), vix_source=_Source(result=_obs(value=40.0)))) == ["BUY"]


# ── 손절은 VIX 와 무관하다 ────────────────────────────────

@pytest.mark.parametrize("make_source", [
    lambda: _Source(error=RuntimeError("테스트")),
    lambda: _Source(result=None),
    lambda: _Source(result=_obs(value=40.0)),
], ids=["failing", "none", "high"])
def test_stop_loss_still_sells_when_the_vix_is_bad(conn, bot, vix_on, monkeypatch, make_source):
    balance = _stop_loss_setup(conn)
    assert _sides(_run(conn, monkeypatch, balance=balance, vix_source=make_source())) == ["SELL"]


# ── _make_vix_source ──────────────────────────────────────

def test_make_vix_source_returns_none_when_the_filter_is_off(monkeypatch):
    monkeypatch.setattr(config, "VIX_FILTER_ENABLED", False)
    assert trader._make_vix_source() is None


def test_make_vix_source_returns_what_the_feed_returns(vix_on, monkeypatch):
    sentinel = _obs()
    calls = []
    monkeypatch.setattr(vix_feed, "fetch_latest_vix", lambda *a, **k: calls.append(1) or sentinel)
    source = trader._make_vix_source()
    assert callable(source)
    assert source(db.now_kst()) is sentinel
    assert len(calls) == 1


def test_make_vix_source_lets_feed_errors_through(vix_on, monkeypatch):
    def boom(*a, **k):
        raise vix_feed.VixFeedError("테스트")

    monkeypatch.setattr(vix_feed, "fetch_latest_vix", boom)
    with pytest.raises(vix_feed.VixFeedError):
        trader._make_vix_source()(db.now_kst())


# ── run_domestic_cycle: 배선 ──────────────────────────────

@pytest.mark.parametrize("enabled", [True, False])
def test_run_domestic_cycle_hands_the_vix_source_only_when_enabled(conn, vix_on, monkeypatch, enabled):
    monkeypatch.setattr(config, "VIX_FILTER_ENABLED", enabled)
    monkeypatch.setattr(trader, "_state_conn", lambda: conn)
    monkeypatch.setattr(config, "DOMESTIC_TICKER", SYMBOL)
    monkeypatch.setattr(trader.kd, "get_domestic_balance", lambda ticker: {
        "quantity": 2.0, "avg_price_krw": 23_000.0, "profit_rate": -4.3,
        "total_asset_krw": 1_000_000.0, "cash_krw": 900_000.0})
    monkeypatch.setattr(trader.kd, "get_domestic_price", lambda ticker: 22_000.0)
    monkeypatch.setattr(trader.broker_module, "for_market", lambda *a, **k: None)
    captured = {}
    monkeypatch.setattr(trader, "_run_cycle", lambda *a, **k: captured.update(k))

    trader.run_domestic_cycle(0)

    if enabled:
        assert callable(captured.get("vix_source"))
    else:
        assert captured.get("vix_source") is None


def test_only_the_domestic_cycle_hands_over_a_vix_source():
    tree = ast.parse((ROOT / "trader.py").read_text(encoding="utf-8"))
    found = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name in ("run_domestic_cycle", "run_overseas_cycle"):
            keywords = set()
            for sub in ast.walk(node):
                if isinstance(sub, ast.Call) and getattr(sub.func, "id", None) == "_run_cycle":
                    keywords |= {k.arg for k in sub.keywords}
            found[node.name] = keywords
    assert set(found) == {"run_domestic_cycle", "run_overseas_cycle"}
    assert "vix_source" in found["run_domestic_cycle"]
    assert "vix_source" not in found["run_overseas_cycle"]
