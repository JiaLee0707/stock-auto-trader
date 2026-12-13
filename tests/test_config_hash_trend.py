"""
T10b-1: db.config_hash() 에 추세 필터 설정(ENTRY_TREND_FILTER_ENABLED·ENTRY_TREND_SMA_PERIOD)이 들어 있는지 고정한다.

빠져 있으면 추세 필터를 켠 채 낸 주문과 끈 채 낸 주문이 같은 지문을 가져
"어떤 설정으로 낸 주문인지" 추적이 어긋난다. 설정 값은 monkeypatch 로 바꾸고 DB 는 쓰지 않는다.
"""
import pytest

import config
import db

TREND_SETTINGS = ("ENTRY_TREND_FILTER_ENABLED", "ENTRY_TREND_SMA_PERIOD")


def _changed(value):
    """현재 설정 값과 다른 값을 만든다. 다룰 수 없는 형식이면 시험 자체를 실패시킨다."""
    if isinstance(value, bool):
        return not value
    if isinstance(value, (int, float)):
        return value + 1
    raise AssertionError(f"해시 시험이 다룰 수 없는 설정 값 형식: {type(value).__name__}")


@pytest.mark.parametrize("name", TREND_SETTINGS)
def test_config_hash_changes_with_entry_trend_setting(monkeypatch, name):
    before = db.config_hash()
    monkeypatch.setattr(config, name, _changed(getattr(config, name)))
    assert db.config_hash() != before, f"{name} 가 config_hash 에 반영되지 않는다"
