"""
T10b-2: entry_filters — 이벤트 차단일·VIX 진입 필터의 순수 판정.

네트워크·DB·설정을 쓰지 않는다. 필터가 켜져 있는데 입력이 없거나 이상하면 통과가 아니라 차단이어야 하고
(모르면 사지 않는다), 꺼져 있으면 어떤 입력이든 통과여야 한다. 경계값(상한과 같음·허용 나이와 같음)은 통과다.
"""
import ast
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pytest

import entry_filters as ef
import models

ROOT = Path(__file__).resolve().parent.parent
TODAY = date(2026, 12, 4)
OBS = ef.VixObservation
DATES = ["2026-12-04", "2026-12-24"]
NEW_REASONS = ("HOLD_EVENT_FILTER", "HOLD_VIX_FILTER", "HOLD_VIX_UNAVAILABLE")


# ── parse_date_list ───────────────────────────────────────

def test_parse_returns_sorted_unique_dates():
    dates, invalid = ef.parse_date_list(["2026-12-31", "2026-12-24", " 2026-12-24 "])
    assert dates == [date(2026, 12, 24), date(2026, 12, 31)]
    assert invalid == []


def test_parse_accepts_comma_separated_string_with_trailing_comma():
    dates, invalid = ef.parse_date_list("2026-12-24, 2026-12-31,")
    assert dates == [date(2026, 12, 24), date(2026, 12, 31)]
    assert invalid == []


def test_parse_ignores_blank_items():
    assert ef.parse_date_list(["", "   ", "2026-12-24"]) == ([date(2026, 12, 24)], [])


def test_parse_none_is_empty():
    assert ef.parse_date_list(None) == ([], [])


def test_parse_returns_valid_and_invalid_together():
    dates, invalid = ef.parse_date_list(["2026-12-24", "bad"])
    assert dates == [date(2026, 12, 24)]
    assert invalid == ["bad"]


BAD_DATES = [
    "20261224", "2026/12/24", "2026-1-24", "12-24-2026", "2026-12-24T00:00",
    "２０２６-１２-２４", "2026-13-01", "2026-02-30", "abcd-ef-gh", "2026-12-24 extra",
]


@pytest.mark.parametrize("bad", BAD_DATES)
def test_parse_reports_unparseable_items(bad):
    dates, invalid = ef.parse_date_list([bad])
    assert dates == []
    assert invalid == [bad]


def test_parse_reports_non_string_items():
    dates, invalid = ef.parse_date_list([20261224, None, date(2026, 12, 24)])
    assert dates == []
    assert len(invalid) == 3


def test_parse_reports_non_iterable_input_without_raising():
    dates, invalid = ef.parse_date_list(20261224)
    assert dates == []
    assert len(invalid) == 1


# ── kst_date ──────────────────────────────────────────────

def test_kst_date_uses_the_kst_calendar_day():
    utc = timezone.utc
    assert ef.kst_date(datetime(2026, 12, 3, 14, 59, tzinfo=utc)) == date(2026, 12, 3)
    assert ef.kst_date(datetime(2026, 12, 3, 15, 0, tzinfo=utc)) == date(2026, 12, 4)


def test_kst_date_of_a_kst_time_is_unchanged():
    assert ef.kst_date(datetime(2026, 12, 4, 0, 0, tzinfo=ef.KST)) == date(2026, 12, 4)
    assert ef.kst_date(datetime(2026, 12, 4, 23, 59, tzinfo=ef.KST)) == date(2026, 12, 4)


def test_kst_date_converts_other_offsets():
    new_york = timezone(timedelta(hours=-5))
    assert ef.kst_date(datetime(2026, 12, 3, 20, 0, tzinfo=new_york)) == date(2026, 12, 4)
    assert ef.kst_date(datetime(2026, 12, 3, 9, 0, tzinfo=new_york)) == date(2026, 12, 3)


def test_kst_date_rejects_naive_and_non_datetime_values():
    with pytest.raises(ValueError):
        ef.kst_date(datetime(2026, 12, 4, 10, 0))
    with pytest.raises(ValueError):
        ef.kst_date("2026-12-04")
    with pytest.raises(ValueError):
        ef.kst_date(date(2026, 12, 4))


# ── event_block ───────────────────────────────────────────

def test_event_filter_disabled_always_passes():
    assert ef.event_block(False, DATES, TODAY) is None
    assert ef.event_block(False, [], TODAY) is None
    assert ef.event_block(False, ["bad"], TODAY) is None
    assert ef.event_block(False, DATES, "not a date") is None


def test_event_filter_blocks_a_listed_day():
    block = ef.event_block(True, DATES, TODAY)
    assert block.reason == models.HOLD_EVENT_FILTER
    assert "2026-12-04" in block.detail


def test_event_filter_passes_unlisted_days_including_neighbors():
    for day in (date(2026, 12, 3), date(2026, 12, 5), date(2026, 12, 23), date(2026, 12, 25)):
        assert ef.event_block(True, DATES, day) is None


def test_event_filter_accepts_a_comma_separated_string():
    assert ef.event_block(True, "2026-12-04,2026-12-24", TODAY).reason == models.HOLD_EVENT_FILTER
    assert ef.event_block(True, "2026-12-04,2026-12-24", date(2026, 12, 5)) is None


@pytest.mark.parametrize("empty", [[], "", [" "], None])
def test_event_filter_blocks_when_the_list_is_empty(empty):
    block = ef.event_block(True, empty, TODAY)
    assert block is not None
    assert block.reason == models.HOLD_EVENT_FILTER


@pytest.mark.parametrize("day", [date(2026, 12, 10), date(2026, 12, 24)])
def test_event_filter_blocks_when_any_item_is_unparseable(day):
    block = ef.event_block(True, ["2026-12-24", "2026/12/25"], day)
    assert block is not None
    assert block.reason == models.HOLD_EVENT_FILTER


@pytest.mark.parametrize("bad_today", ["2026-12-04", datetime(2026, 12, 4, 10, 0), None, 20261204])
def test_event_filter_blocks_when_today_is_not_a_date(bad_today):
    block = ef.event_block(True, DATES, bad_today)
    assert block is not None
    assert block.reason == models.HOLD_EVENT_FILTER


# ── vix_block ─────────────────────────────────────────────

MAX, AGE = 25.0, 3


def _obs(days_ago=2, value=18.4):
    return OBS(TODAY - timedelta(days=days_ago), value)


def _vix(obs, enabled=True, today=TODAY, entry_max=MAX, max_age=AGE):
    return ef.vix_block(enabled, obs, today, entry_max, max_age)


def test_vix_filter_disabled_always_passes():
    assert _vix(None, enabled=False) is None
    assert _vix(_obs(value=99.0), enabled=False) is None
    assert _vix(_obs(days_ago=30), enabled=False) is None
    assert _vix(_obs(), enabled=False, entry_max=None) is None


def test_vix_missing_observation_blocks_as_unavailable():
    block = _vix(None)
    assert block.reason == models.HOLD_VIX_UNAVAILABLE


def test_vix_threshold_boundary_equal_passes_and_above_blocks():
    assert _vix(_obs(value=24.99)) is None
    assert _vix(_obs(value=25.0)) is None
    block = _vix(_obs(value=25.01))
    assert block.reason == models.HOLD_VIX_FILTER
    assert "25.01" in block.detail


def test_vix_age_boundary_equal_passes_and_older_blocks():
    assert _vix(_obs(days_ago=0)) is None
    assert _vix(_obs(days_ago=3)) is None
    block = _vix(_obs(days_ago=4))
    assert block.reason == models.HOLD_VIX_UNAVAILABLE


def test_vix_max_age_zero_requires_a_same_day_observation():
    assert _vix(_obs(days_ago=0), max_age=0) is None
    assert _vix(_obs(days_ago=1), max_age=0).reason == models.HOLD_VIX_UNAVAILABLE


def test_vix_future_observation_blocks_as_unavailable():
    block = _vix(_obs(days_ago=-1))
    assert block.reason == models.HOLD_VIX_UNAVAILABLE


def test_vix_stale_takes_precedence_over_a_high_value():
    block = _vix(_obs(days_ago=10, value=50.0))
    assert block.reason == models.HOLD_VIX_UNAVAILABLE


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), float("-inf"), 0, 0.0, -1.0, True, "18.4", None, 10 ** 400])
def test_vix_bad_value_blocks_as_unavailable(bad):
    block = _vix(OBS(TODAY - timedelta(days=1), bad))
    assert block is not None
    assert block.reason == models.HOLD_VIX_UNAVAILABLE


@pytest.mark.parametrize("bad_day", [datetime(2026, 12, 3, 0, 0), "2026-12-03", None, 20261203])
def test_vix_bad_observation_day_blocks_as_unavailable(bad_day):
    block = _vix(OBS(bad_day, 18.4))
    assert block is not None
    assert block.reason == models.HOLD_VIX_UNAVAILABLE


@pytest.mark.parametrize("not_obs", [(TODAY, 18.4), {"day": TODAY, "value": 18.4}, 18.4, "18.4"])
def test_vix_non_observation_object_blocks_as_unavailable(not_obs):
    block = _vix(not_obs)
    assert block is not None
    assert block.reason == models.HOLD_VIX_UNAVAILABLE


@pytest.mark.parametrize("bad_max", [None, 0, -1.0, float("nan"), float("inf"), "25", True])
def test_vix_bad_entry_max_blocks_as_unavailable(bad_max):
    block = _vix(_obs(), entry_max=bad_max)
    assert block is not None
    assert block.reason == models.HOLD_VIX_UNAVAILABLE


@pytest.mark.parametrize("bad_age", [None, -1, float("nan"), float("inf"), "3", True])
def test_vix_bad_max_age_blocks_as_unavailable(bad_age):
    block = _vix(_obs(), max_age=bad_age)
    assert block is not None
    assert block.reason == models.HOLD_VIX_UNAVAILABLE


@pytest.mark.parametrize("bad_today", ["2026-12-04", datetime(2026, 12, 4, 10, 0), None])
def test_vix_bad_today_blocks_as_unavailable(bad_today):
    block = _vix(_obs(), today=bad_today)
    assert block is not None
    assert block.reason == models.HOLD_VIX_UNAVAILABLE


# ── 순수성 ────────────────────────────────────────────────

def _module_ast():
    return ast.parse((ROOT / "entry_filters.py").read_text(encoding="utf-8"))


def test_entry_filters_imports_only_pure_modules():
    allowed = {"math", "re", "dataclasses", "datetime", "models"}
    found = set()
    for node in ast.walk(_module_ast()):
        if isinstance(node, ast.Import):
            found |= {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            found.add((node.module or "").split(".")[0])
    assert found <= allowed, sorted(found - allowed)


def test_entry_filters_does_not_read_clock_environment_or_files():
    banned_calls = {"now", "today", "utcnow", "getenv", "open", "time"}
    hits = set()
    for node in ast.walk(_module_ast()):
        if isinstance(node, ast.Call):
            func = node.func
            name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", None)
            if name in banned_calls:
                hits.add(name)
        if isinstance(node, ast.Attribute) and node.attr == "environ":
            hits.add("environ")
    assert not hits, sorted(hits)


# ── 새 HOLD 사유 ──────────────────────────────────────────

def test_new_hold_reasons_are_distinct_from_every_other_reason():
    values = [getattr(models, name) for name in NEW_REASONS]
    assert values == ["EVENT_FILTER", "VIX_FILTER", "VIX_UNAVAILABLE"]
    assert len(set(values)) == 3
    others = {v for k, v in vars(models).items()
              if k.startswith("HOLD_") and k not in NEW_REASONS and isinstance(v, str)}
    assert not (set(values) & others)
