"""
T10b-3: 이벤트 차단일 필터를 설정·시작 검증·판단·지문에 연결한다.

  - 설정 기본값은 꺼짐이고, 켰는데 목록이 비었거나 형식이 틀리면 시작을 거부한다(`config.risk_config_error`)
  - `strategy.params_from_config()` 가 새 키를 항상 채운다 — 선택 키라 `_REQUIRED_PARAMS` 에는 없고,
    운영 경로에서 키가 빠지면 필터가 조용히 꺼지므로 시험으로 고정한다
  - `decide()`: 신호가 있는 날 차단일이면 HOLD(EVENT_FILTER). 청산은 막지 않고, 킬스위치가 먼저이며, AI 필터보다 앞이다
  - `db.config_hash()` 에 반영된다(해석한 날짜를 정렬해 넣는다)
실제 API·DB 는 쓰지 않는다.
"""
import ast
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd
import pytest

import config
import db
import history
import models
import strategy

ROOT = Path(__file__).resolve().parent.parent
KST = ZoneInfo("Asia/Seoul")
NEW_KEYS = ("event_filter_enabled", "no_entry_dates")
LISTED = "2026-10-23"
EVENT_ON = dict(event_filter_enabled=True, no_entry_dates=LISTED)


def _config_default(name):
    """config.py 에서 `NAME = os.getenv("NAME", <기본값>)...` 의 기본값 문자열을 소스에서 읽는다."""
    tree = ast.parse((ROOT / "config.py").read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
            for sub in ast.walk(node.value):
                if (isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute)
                        and sub.func.attr == "getenv" and len(sub.args) >= 2
                        and isinstance(sub.args[1], ast.Constant)):
                    return sub.args[1].value
    raise AssertionError(f"{name} 의 os.getenv 기본값을 찾지 못했다")


# ── 설정 기본값과 시작 검증 ───────────────────────────────

BASE = dict(capital_cap_krw=200000.0, max_drawdown_pct=5.0, daily_loss_limit_pct=2.0,
            halt_action="hold", overseas_enabled=False)


def test_event_filter_defaults_are_off_and_empty():
    assert _config_default("EVENT_FILTER_ENABLED") == "false"
    assert _config_default("NO_ENTRY_DATES") == ""


def test_risk_config_without_event_arguments_is_unchanged():
    assert config.risk_config_error(**BASE) is None


def test_disabled_event_filter_accepts_any_list():
    for dates in (None, "", "bad", ["2026/12/24"], "2026-12-24"):
        assert config.risk_config_error(**BASE, event_filter_enabled=False, no_entry_dates=dates) is None


def test_enabled_event_filter_accepts_a_valid_list():
    for dates in ("2026-12-24, 2026-12-31", ["2026-12-24"], "2026-12-24,"):
        assert config.risk_config_error(**BASE, event_filter_enabled=True, no_entry_dates=dates) is None


@pytest.mark.parametrize("empty", [None, "", " ", ",", " , "])
def test_enabled_event_filter_rejects_an_empty_list(empty):
    msg = config.risk_config_error(**BASE, event_filter_enabled=True, no_entry_dates=empty)
    assert msg is not None
    assert "NO_ENTRY_DATES" in msg


@pytest.mark.parametrize("bad", ["2026/12/24", "20261224", "2026-13-01", "abc"])
def test_enabled_event_filter_rejects_unparseable_items(bad):
    msg = config.risk_config_error(**BASE, event_filter_enabled=True, no_entry_dates=f"2026-12-24,{bad}")
    assert msg is not None
    assert bad in msg


def test_rejection_message_shows_at_most_three_bad_items():
    msg = config.risk_config_error(**BASE, event_filter_enabled=True, no_entry_dates="b1,b2,b3,b4")
    assert "b1" in msg and "b3" in msg
    assert "b4" not in msg


@pytest.fixture
def valid_risk_config(monkeypatch):
    values = dict(CAPITAL_CAP_KRW=200000.0, MAX_DRAWDOWN_PCT=5.0, DAILY_LOSS_LIMIT_PCT=2.0, HALT_ACTION="hold",
                  IS_OVERSEAS_ENABLED=False, MAX_CONSECUTIVE_ERRORS=5, UNKNOWN_TIMEOUT_MINUTES=120.0,
                  BARS_MAX_LAG_SESSIONS=0)
    for name, value in values.items():
        monkeypatch.setattr(config, name, value)


def test_enforce_accepts_a_disabled_filter_even_with_a_bad_list(valid_risk_config, monkeypatch):
    monkeypatch.setattr(config, "EVENT_FILTER_ENABLED", False)
    monkeypatch.setattr(config, "NO_ENTRY_DATES", "bad")
    config.enforce_risk_config()


def test_enforce_accepts_an_enabled_filter_with_a_valid_list(valid_risk_config, monkeypatch):
    monkeypatch.setattr(config, "EVENT_FILTER_ENABLED", True)
    monkeypatch.setattr(config, "NO_ENTRY_DATES", "2026-12-24")
    config.enforce_risk_config()


@pytest.mark.parametrize("raw", ["", "bad,2026-12-24"])
def test_enforce_exits_when_the_enabled_filter_has_a_bad_list(valid_risk_config, monkeypatch, raw):
    monkeypatch.setattr(config, "EVENT_FILTER_ENABLED", True)
    monkeypatch.setattr(config, "NO_ENTRY_DATES", raw)
    with pytest.raises(SystemExit):
        config.enforce_risk_config()


# ── params ────────────────────────────────────────────────

def test_params_from_config_carries_the_event_filter_settings(monkeypatch):
    monkeypatch.setattr(config, "EVENT_FILTER_ENABLED", True)
    monkeypatch.setattr(config, "NO_ENTRY_DATES", LISTED)
    params = strategy.params_from_config()
    assert params["event_filter_enabled"] is True
    assert params["no_entry_dates"] == LISTED


def test_merge_params_fills_the_event_filter_settings_from_config(monkeypatch):
    monkeypatch.setattr(config, "EVENT_FILTER_ENABLED", True)
    monkeypatch.setattr(config, "NO_ENTRY_DATES", LISTED)
    merged = strategy.merge_params({"market": "domestic"})
    assert merged["event_filter_enabled"] is True
    assert merged["no_entry_dates"] == LISTED


def test_new_keys_are_optional_for_decide():
    for key in NEW_KEYS:
        assert key not in strategy._REQUIRED_PARAMS


# ── decide() ──────────────────────────────────────────────

_BUY_CLOSES = [100 + i * 0.5 for i in range(29)] + [95.0]
_NO_SIGNAL_CLOSES = [100 + i * 0.5 for i in range(30)]
_TODAY = datetime(2026, 10, 23, 10, 0, tzinfo=KST)


def _bars(closes, today) -> pd.DataFrame:
    """종가 리스트 → 확정 일봉 DataFrame(과거 → 최신). 마지막 봉은 `today` 의 전날이다."""
    rows = []
    base = today - timedelta(days=len(closes))
    for i, close in enumerate(closes):
        rows.append({
            "date": (base + timedelta(days=i)).isoformat(),
            "open": close, "high": close, "low": close,
            "close": close, "volume": 1000.0,
        })
    return pd.DataFrame(rows, columns=history.COLUMNS)


def _snapshot(closes=_BUY_CLOSES, price=95.0, now=_TODAY) -> models.MarketSnapshot:
    kst_day = now.astimezone(KST).date()
    return models.MarketSnapshot(symbol="QQQ", bars=_bars(closes, kst_day), last_price=price, now=now)


def _position(qty=0.0, avg=0.0) -> models.PositionView:
    return models.PositionView(qty=qty, avg_price=avg, entry_date=None, peak_price=None)


def _params(**over) -> dict:
    """테스트용 파라미터 — `.env` 값에 의존하지 않도록 요구 키를 전부 명시한다(`tests/test_decide.py` 와 같은 값)."""
    base = {
        "use_indicators": True,
        "rsi_period": 14,
        "rsi_oversold": 30.0,
        "rsi_overbought": 70.0,
        "bb_period": 20,
        "bb_num_std": 2.0,
        "market": "overseas",
        "fx_rate": 1.0,
        "capital_cap_krw": 0,
        "ai_filter_enabled": True,
        "ai_score_floor": -50,
        "max_buys_per_day": 2,
        "min_buy_interval_hours": 2.0,
        "entry_trend_filter_enabled": False,
        "entry_trend_sma_period": 200,
        "dip_threshold": -1.5,
        "sizing": {
            "risk_per_trade_pct": 1.0,
            "max_position_pct": 45.0,
            "max_open_positions": 2,
            "max_total_exposure_pct": 90.0,
        },
        "exit": {
            "take_profit_pct": 3.0,
            "stop_loss_pct": -3.0,
            "stop_loss_atr_mult": 0.0,
            "max_hold_trading_days": 7,
            "trailing_stop_enabled": False,
            "trailing_activate_pct": 2.0,
            "trailing_gap_pct": 1.0,
            "overbought_exit_enabled": False,
        },
    }
    for key, value in over.items():
        if key in ("sizing", "exit"):
            base[key] = dict(base[key], **value)
        else:
            base[key] = value
    return base


def _decide(snapshot=None, position=None, params=None, ai_score=0):
    return strategy.decide(snapshot or _snapshot(), position or _position(),
                           models.AccountView(equity=1_000_000.0, cash=1_000_000.0),
                           params or _params(), models.DayCounters(), ai_score=ai_score)


def test_filter_off_changes_nothing():
    baseline = _decide()
    assert baseline.action == models.BUY
    assert _decide(params=_params(event_filter_enabled=False, no_entry_dates=LISTED)) == baseline


def test_listed_day_blocks_a_buy_signal():
    d = _decide(params=_params(**EVENT_ON))
    assert d.is_hold
    assert d.reason == models.HOLD_EVENT_FILTER
    assert LISTED in d.meta["detail"]
    assert d.meta["rsi"] is not None       # 신호 정보는 meta 에 남는다


def test_unlisted_day_still_buys():
    d = _decide(params=_params(event_filter_enabled=True, no_entry_dates="2026-10-24"))
    assert d.action == models.BUY


def test_no_signal_is_not_hidden_by_the_filter():
    d = _decide(snapshot=_snapshot(closes=_NO_SIGNAL_CLOSES, price=115.0), params=_params(**EVENT_ON))
    assert d.reason == models.HOLD_NO_SIGNAL


@pytest.mark.parametrize("avg", [100.0, 90.0])      # 손절(-5%), 목표가(+5.6%)
def test_exit_decisions_are_the_same_with_or_without_the_filter(avg):
    pos = _position(qty=10.0, avg=avg)
    assert _decide(position=pos, params=_params(**EVENT_ON)) == _decide(position=pos)


def test_the_exit_scenarios_really_sell_on_a_listed_day():
    for avg in (100.0, 90.0):
        d = _decide(position=_position(qty=10.0, avg=avg), params=_params(**EVENT_ON))
        assert d.action == models.SELL


def test_trading_halt_reason_wins_over_the_event_filter():
    d = _decide(params=_params(entries_blocked_reason="RISK 중단", **EVENT_ON))
    assert d.reason == models.HOLD_TRADING_HALTED


def test_event_filter_runs_before_the_ai_filter():
    listed = _decide(params=_params(**EVENT_ON), ai_score=-100)
    assert listed.reason == models.HOLD_EVENT_FILTER
    unlisted = _decide(params=_params(event_filter_enabled=True, no_entry_dates="2026-10-24"), ai_score=-100)
    assert unlisted.reason == models.HOLD_AI_FILTER


@pytest.mark.parametrize("raw", ["", "bad", "2026-10-23,bad"])
def test_enabled_filter_with_an_empty_or_bad_list_blocks_buys(raw):
    d = _decide(params=_params(event_filter_enabled=True, no_entry_dates=raw))
    assert d.reason == models.HOLD_EVENT_FILTER


def test_the_filter_uses_the_kst_calendar_day_of_the_snapshot_time():
    utc = timezone.utc
    early = _snapshot(now=datetime(2026, 10, 22, 15, 30, tzinfo=utc))      # KST 10-23 00:30
    late = _snapshot(now=datetime(2026, 10, 22, 14, 59, tzinfo=utc))       # KST 10-22 23:59
    assert _decide(snapshot=early, params=_params(**EVENT_ON)).reason == models.HOLD_EVENT_FILTER
    assert _decide(snapshot=late, params=_params(**EVENT_ON)).action == models.BUY


def test_params_from_config_settings_drive_decide(monkeypatch):
    monkeypatch.setattr(config, "EVENT_FILTER_ENABLED", True)
    monkeypatch.setattr(config, "NO_ENTRY_DATES", LISTED)
    from_config = {k: v for k, v in strategy.params_from_config().items() if k in NEW_KEYS}
    assert set(from_config) == set(NEW_KEYS)
    assert _decide(params=_params(**from_config)).reason == models.HOLD_EVENT_FILTER
    monkeypatch.setattr(config, "NO_ENTRY_DATES", "2026-10-24")
    from_config = {k: v for k, v in strategy.params_from_config().items() if k in NEW_KEYS}
    assert _decide(params=_params(**from_config)).action == models.BUY


# ── config_hash ───────────────────────────────────────────

def test_config_hash_changes_with_the_event_filter_flag(monkeypatch):
    monkeypatch.setattr(config, "NO_ENTRY_DATES", LISTED)
    monkeypatch.setattr(config, "EVENT_FILTER_ENABLED", False)
    off = db.config_hash()
    monkeypatch.setattr(config, "EVENT_FILTER_ENABLED", True)
    assert db.config_hash() != off


def test_config_hash_changes_with_the_blocked_dates(monkeypatch):
    monkeypatch.setattr(config, "EVENT_FILTER_ENABLED", True)
    monkeypatch.setattr(config, "NO_ENTRY_DATES", "2026-12-24")
    first = db.config_hash()
    monkeypatch.setattr(config, "NO_ENTRY_DATES", "2026-12-25")
    assert db.config_hash() != first


def test_config_hash_ignores_spacing_order_and_duplicates(monkeypatch):
    monkeypatch.setattr(config, "EVENT_FILTER_ENABLED", True)
    monkeypatch.setattr(config, "NO_ENTRY_DATES", "2026-12-24,2026-12-25")
    first = db.config_hash()
    for raw in ("2026-12-25, 2026-12-24", " 2026-12-24 ,2026-12-25,2026-12-24,", "2026-12-25,2026-12-24"):
        monkeypatch.setattr(config, "NO_ENTRY_DATES", raw)
        assert db.config_hash() == first, raw


def test_config_hash_distinguishes_an_unparseable_list_from_an_empty_one(monkeypatch):
    monkeypatch.setattr(config, "EVENT_FILTER_ENABLED", True)
    monkeypatch.setattr(config, "NO_ENTRY_DATES", "")
    empty = db.config_hash()
    monkeypatch.setattr(config, "NO_ENTRY_DATES", "bad")
    assert db.config_hash() != empty
