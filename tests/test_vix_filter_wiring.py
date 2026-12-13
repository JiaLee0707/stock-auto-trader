"""
T10b-4b: VIX 필터를 설정·시작 검증·판단·지문에 연결한다.

  - `entry_filters.parse_positive_float/int`: 환경변수 문자열을 엄격히 해석한다(해석하지 못하면 None)
  - 설정 기본값은 꺼짐이고 임계값·허용 나이에는 기본값이 없다. 켰는데 비었거나 형식이 틀리면 시작을 거부한다
  - `strategy.params_from_config()` 가 새 키를 채운다(선택 키라 `_REQUIRED_PARAMS` 에는 없다). 관측 한 건(`vix_observation`)은 사이클이 싣는다
  - `decide()`: 신호가 있을 때 VIX 가 상한을 **넘으면** HOLD(VIX_FILTER), 관측이 없거나 오래됐거나 설정을 해석하지 못했으면
    HOLD(VIX_UNAVAILABLE). 청산은 막지 않고, 킬스위치·이벤트 필터가 먼저이며 AI 필터보다 앞이다
  - `db.config_hash()` 에 반영된다(해석한 값을 넣는다)
실제 API·DB 는 쓰지 않는다.
"""
import ast
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd
import pytest

import config
import db
import entry_filters
import history
import models
import strategy

ROOT = Path(__file__).resolve().parent.parent
KST = ZoneInfo("Asia/Seoul")
OBS = entry_filters.VixObservation
NEW_KEYS = ("vix_filter_enabled", "vix_entry_max", "vix_max_age_days")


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


# ── 설정 문자열 해석 ──────────────────────────────────────

@pytest.mark.parametrize("raw, expected", [("25", 25.0), ("25.5", 25.5), (" 12.5 ", 12.5), ("0.5", 0.5), ("007", 7.0)])
def test_parse_positive_float_accepts_plain_decimals(raw, expected):
    assert entry_filters.parse_positive_float(raw) == expected


@pytest.mark.parametrize("raw", ["", " ", "abc", "-1", "+1", "0", "0.0", "nan", "inf", "1e2", "１２", ".5", "25.", "1,5",
                                 "9" * 400, None, 25, True])
def test_parse_positive_float_rejects_everything_else(raw):
    assert entry_filters.parse_positive_float(raw) is None


@pytest.mark.parametrize("raw, expected", [("1", 1), ("30", 30), (" 7 ", 7), ("007", 7)])
def test_parse_positive_int_accepts_plain_integers(raw, expected):
    assert entry_filters.parse_positive_int(raw) == expected


@pytest.mark.parametrize("raw", ["", "0", "-1", "+1", "1.5", "abc", "１２", "1000000", "1_0", None, 5, True])
def test_parse_positive_int_rejects_everything_else(raw):
    assert entry_filters.parse_positive_int(raw) is None


# ── 설정 기본값과 시작 검증 ───────────────────────────────

BASE = dict(capital_cap_krw=200000.0, max_drawdown_pct=5.0, daily_loss_limit_pct=2.0,
            halt_action="hold", overseas_enabled=False)


def test_vix_filter_defaults_are_off_and_have_no_values():
    assert _config_default("VIX_FILTER_ENABLED") == "false"
    assert _config_default("VIX_ENTRY_MAX") == ""
    assert _config_default("VIX_MAX_AGE_DAYS") == ""


def test_risk_config_without_vix_arguments_is_unchanged():
    assert config.risk_config_error(**BASE) is None


def test_disabled_vix_filter_accepts_any_values():
    for entry_max, age in ((None, None), ("", ""), ("abc", "0"), ("25", "3")):
        assert config.risk_config_error(**BASE, vix_filter_enabled=False, vix_entry_max=entry_max,
                                        vix_max_age_days=age) is None


@pytest.mark.parametrize("entry_max, age", [("25", "3"), ("12.5", "10"), (" 30 ", " 5 ")])
def test_enabled_vix_filter_accepts_valid_values(entry_max, age):
    assert config.risk_config_error(**BASE, vix_filter_enabled=True, vix_entry_max=entry_max,
                                    vix_max_age_days=age) is None


@pytest.mark.parametrize("bad", ["", "abc", "0", "-1", "nan", "1e2", None])
def test_enabled_vix_filter_rejects_a_bad_entry_max(bad):
    msg = config.risk_config_error(**BASE, vix_filter_enabled=True, vix_entry_max=bad, vix_max_age_days="3")
    assert msg is not None
    assert "VIX_ENTRY_MAX" in msg


@pytest.mark.parametrize("bad", ["", "0", "1.5", "abc", "-1", None])
def test_enabled_vix_filter_rejects_a_bad_max_age(bad):
    msg = config.risk_config_error(**BASE, vix_filter_enabled=True, vix_entry_max="25", vix_max_age_days=bad)
    assert msg is not None
    assert "VIX_MAX_AGE_DAYS" in msg


@pytest.fixture
def valid_risk_config(monkeypatch):
    values = dict(CAPITAL_CAP_KRW=200000.0, MAX_DRAWDOWN_PCT=5.0, DAILY_LOSS_LIMIT_PCT=2.0, HALT_ACTION="hold",
                  IS_OVERSEAS_ENABLED=False, MAX_CONSECUTIVE_ERRORS=5, UNKNOWN_TIMEOUT_MINUTES=120.0,
                  BARS_MAX_LAG_SESSIONS=0, EVENT_FILTER_ENABLED=False, NO_ENTRY_DATES="")
    for name, value in values.items():
        monkeypatch.setattr(config, name, value)


def test_enforce_accepts_a_disabled_filter_with_empty_values(valid_risk_config, monkeypatch):
    monkeypatch.setattr(config, "VIX_FILTER_ENABLED", False)
    monkeypatch.setattr(config, "VIX_ENTRY_MAX", "")
    monkeypatch.setattr(config, "VIX_MAX_AGE_DAYS", "")
    config.enforce_risk_config()


def test_enforce_accepts_an_enabled_filter_with_valid_values(valid_risk_config, monkeypatch):
    monkeypatch.setattr(config, "VIX_FILTER_ENABLED", True)
    monkeypatch.setattr(config, "VIX_ENTRY_MAX", "25")
    monkeypatch.setattr(config, "VIX_MAX_AGE_DAYS", "3")
    config.enforce_risk_config()


@pytest.mark.parametrize("entry_max, age", [("", "3"), ("25", ""), ("abc", "3"), ("25", "0")])
def test_enforce_exits_when_the_enabled_filter_has_bad_values(valid_risk_config, monkeypatch, entry_max, age):
    monkeypatch.setattr(config, "VIX_FILTER_ENABLED", True)
    monkeypatch.setattr(config, "VIX_ENTRY_MAX", entry_max)
    monkeypatch.setattr(config, "VIX_MAX_AGE_DAYS", age)
    with pytest.raises(SystemExit):
        config.enforce_risk_config()


# ── params ────────────────────────────────────────────────

def test_params_from_config_carries_the_parsed_vix_settings(monkeypatch):
    monkeypatch.setattr(config, "VIX_FILTER_ENABLED", True)
    monkeypatch.setattr(config, "VIX_ENTRY_MAX", "25.5")
    monkeypatch.setattr(config, "VIX_MAX_AGE_DAYS", "3")
    params = strategy.params_from_config()
    assert params["vix_filter_enabled"] is True
    assert params["vix_entry_max"] == 25.5
    assert params["vix_max_age_days"] == 3


def test_params_from_config_turns_unparseable_settings_into_none(monkeypatch):
    monkeypatch.setattr(config, "VIX_ENTRY_MAX", "abc")
    monkeypatch.setattr(config, "VIX_MAX_AGE_DAYS", "1.5")
    params = strategy.params_from_config()
    assert params["vix_entry_max"] is None
    assert params["vix_max_age_days"] is None


def test_observation_is_supplied_by_the_cycle_not_by_config():
    assert "vix_observation" not in strategy.params_from_config()


def test_merge_params_fills_the_vix_settings_from_config(monkeypatch):
    monkeypatch.setattr(config, "VIX_FILTER_ENABLED", True)
    monkeypatch.setattr(config, "VIX_ENTRY_MAX", "25")
    monkeypatch.setattr(config, "VIX_MAX_AGE_DAYS", "3")
    merged = strategy.merge_params({"market": "domestic"})
    assert (merged["vix_filter_enabled"], merged["vix_entry_max"], merged["vix_max_age_days"]) == (True, 25.0, 3)


def test_new_keys_are_optional_for_decide():
    for key in NEW_KEYS + ("vix_observation",):
        assert key not in strategy._REQUIRED_PARAMS


# ── decide() ──────────────────────────────────────────────

_BUY_CLOSES = [100 + i * 0.5 for i in range(29)] + [95.0]
_NO_SIGNAL_CLOSES = [100 + i * 0.5 for i in range(30)]
_TODAY = datetime(2026, 10, 23, 10, 0, tzinfo=KST)
LISTED = "2026-10-23"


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


def _vix(value=18.4, days_ago=2, **over):
    """VIX 필터를 켠 params. 관측일은 `_TODAY`(KST 2026-10-23) 기준 `days_ago` 일 전이다."""
    base = dict(vix_filter_enabled=True, vix_entry_max=25.0, vix_max_age_days=3,
                vix_observation=OBS(date(2026, 10, 23) - timedelta(days=days_ago), value))
    base.update(over)
    return _params(**base)


def _decide(snapshot=None, position=None, params=None, ai_score=0):
    return strategy.decide(snapshot or _snapshot(), position or _position(),
                           models.AccountView(equity=1_000_000.0, cash=1_000_000.0),
                           params or _params(), models.DayCounters(), ai_score=ai_score)


def test_filter_off_changes_nothing():
    baseline = _decide()
    assert baseline.action == models.BUY
    off = _params(vix_filter_enabled=False, vix_entry_max=25.0, vix_max_age_days=3,
                  vix_observation=OBS(date(2026, 10, 21), 99.0))
    assert _decide(params=off) == baseline


def test_an_acceptable_vix_still_buys():
    assert _decide(params=_vix()).action == models.BUY


def test_vix_above_the_limit_blocks_a_buy_signal():
    d = _decide(params=_vix(value=25.01))
    assert d.is_hold
    assert d.reason == models.HOLD_VIX_FILTER
    assert "25.01" in d.meta["detail"]
    assert d.meta["rsi"] is not None       # 신호 정보는 meta 에 남는다


def test_vix_equal_to_the_limit_passes():
    assert _decide(params=_vix(value=25.0)).action == models.BUY


def test_a_missing_observation_blocks_as_unavailable():
    params = _params(vix_filter_enabled=True, vix_entry_max=25.0, vix_max_age_days=3)
    d = _decide(params=params)
    assert d.reason == models.HOLD_VIX_UNAVAILABLE


def test_observation_age_boundary_equal_passes_and_older_blocks():
    assert _decide(params=_vix(days_ago=3)).action == models.BUY
    assert _decide(params=_vix(days_ago=4)).reason == models.HOLD_VIX_UNAVAILABLE


@pytest.mark.parametrize("over", [dict(vix_entry_max=None), dict(vix_max_age_days=None)])
def test_unparseable_settings_block_as_unavailable(over):
    assert _decide(params=_vix(**over)).reason == models.HOLD_VIX_UNAVAILABLE


def test_no_signal_is_not_hidden_by_the_filter():
    d = _decide(snapshot=_snapshot(closes=_NO_SIGNAL_CLOSES, price=115.0), params=_vix(value=40.0))
    assert d.reason == models.HOLD_NO_SIGNAL


@pytest.mark.parametrize("avg", [100.0, 90.0])      # 손절(-5%), 목표가(+5.6%)
def test_exit_decisions_do_not_depend_on_vix(avg):
    pos = _position(qty=10.0, avg=avg)
    unavailable = _params(vix_filter_enabled=True, vix_entry_max=25.0, vix_max_age_days=3)
    baseline = _decide(position=pos)
    assert baseline.action == models.SELL
    assert _decide(position=pos, params=_vix(value=40.0)) == baseline
    assert _decide(position=pos, params=unavailable) == baseline


def test_trading_halt_reason_wins_over_the_vix_filter():
    d = _decide(params=_vix(value=40.0, entries_blocked_reason="RISK 중단"))
    assert d.reason == models.HOLD_TRADING_HALTED


def test_the_filters_run_in_order_event_then_vix_then_ai():
    event_day = _vix(value=40.0, event_filter_enabled=True, no_entry_dates=LISTED)
    assert _decide(params=event_day, ai_score=-100).reason == models.HOLD_EVENT_FILTER
    other_day = _vix(value=40.0, event_filter_enabled=True, no_entry_dates="2026-10-24")
    assert _decide(params=other_day, ai_score=-100).reason == models.HOLD_VIX_FILTER
    calm = _vix(value=18.4, event_filter_enabled=True, no_entry_dates="2026-10-24")
    assert _decide(params=calm, ai_score=-100).reason == models.HOLD_AI_FILTER


def test_observation_age_uses_the_kst_calendar_day_of_the_snapshot_time():
    utc = timezone.utc
    early = _snapshot(now=datetime(2026, 10, 22, 15, 30, tzinfo=utc))      # KST 10-23 00:30 → 10-19 관측은 4일 전
    late = _snapshot(now=datetime(2026, 10, 22, 14, 59, tzinfo=utc))       # KST 10-22 23:59 → 10-19 관측은 3일 전
    params = _vix(days_ago=4)                                              # 관측일 2026-10-19
    assert _decide(snapshot=early, params=params).reason == models.HOLD_VIX_UNAVAILABLE
    assert _decide(snapshot=late, params=params).action == models.BUY


def test_params_from_config_settings_drive_decide(monkeypatch):
    monkeypatch.setattr(config, "VIX_FILTER_ENABLED", True)
    monkeypatch.setattr(config, "VIX_ENTRY_MAX", "25")
    monkeypatch.setattr(config, "VIX_MAX_AGE_DAYS", "3")
    from_config = {k: v for k, v in strategy.params_from_config().items() if k in NEW_KEYS}
    assert set(from_config) == set(NEW_KEYS)
    calm = _params(vix_observation=OBS(date(2026, 10, 21), 18.4), **from_config)
    assert _decide(params=calm).action == models.BUY
    storm = _params(vix_observation=OBS(date(2026, 10, 21), 40.0), **from_config)
    assert _decide(params=storm).reason == models.HOLD_VIX_FILTER


# ── config_hash ───────────────────────────────────────────

@pytest.fixture
def vix_config(monkeypatch):
    monkeypatch.setattr(config, "VIX_FILTER_ENABLED", True)
    monkeypatch.setattr(config, "VIX_ENTRY_MAX", "25")
    monkeypatch.setattr(config, "VIX_MAX_AGE_DAYS", "3")


def test_config_hash_changes_with_the_vix_filter_flag(vix_config, monkeypatch):
    on = db.config_hash()
    monkeypatch.setattr(config, "VIX_FILTER_ENABLED", False)
    assert db.config_hash() != on


def test_config_hash_changes_with_the_vix_limit(vix_config, monkeypatch):
    first = db.config_hash()
    monkeypatch.setattr(config, "VIX_ENTRY_MAX", "26")
    assert db.config_hash() != first


def test_config_hash_changes_with_the_vix_max_age(vix_config, monkeypatch):
    first = db.config_hash()
    monkeypatch.setattr(config, "VIX_MAX_AGE_DAYS", "4")
    assert db.config_hash() != first


def test_config_hash_ignores_how_the_numbers_are_spelled(vix_config, monkeypatch):
    first = db.config_hash()
    monkeypatch.setattr(config, "VIX_ENTRY_MAX", " 25.0 ")
    monkeypatch.setattr(config, "VIX_MAX_AGE_DAYS", "03")
    assert db.config_hash() == first
