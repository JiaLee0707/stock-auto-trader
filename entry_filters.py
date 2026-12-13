"""
T10b: 신규 매수 진입 필터의 순수 판정 — 이벤트 차단일 필터와 VIX 필터.

**I/O·시계·설정을 읽지 않는다.** 값은 전부 인자로 받는다(AGENTS.md 순수 함수 규약).
`strategy.decide()` 가 부르고, 백테스트(T11)도 같은 함수를 쓴다. VIX 를 가져오는 네트워크 코드는 이 모듈의 일이 아니다.

원칙: **모르면 사지 않는다.** 필터가 켜져 있는데 입력이 없거나 이상하면(값 없음·오래됨·미래 날짜·NaN·설정 오류)
"통과"가 아니라 "차단"을 돌려준다. 필터가 꺼져 있으면 항상 `None`(통과)이다.
차단은 신규 매수에만 쓴다 — 청산은 `decide()` 가 먼저 판단하므로 이 모듈이 막지 않는다.

날짜 기준은 시장과 무관하게 KST(한국 표준시) 달력일이다. 한국은 일광절약이 없어 고정 +9 오프셋이 정확하다.
"""
import math
import re
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone

import models

KST = timezone(timedelta(hours=9))
_ISO_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


@dataclass(frozen=True)
class FilterBlock:
    """신규 매수를 막는 이유. `reason` 은 `models.HOLD_*` 상수, `detail` 은 로그에 남는 한 줄 설명이다."""
    reason: str
    detail: str


@dataclass(frozen=True)
class VixObservation:
    """VIX 한 건. `day` 는 값의 관측일(date), `value` 는 지수 값이다."""
    day: date
    value: float


def kst_date(now):
    """tz-aware 시각의 KST 달력일. naive 는 받지 않는다(조용히 KST 로 승격하면 날짜가 어긋난다)."""
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("kst_date 는 tz-aware datetime 만 받습니다")
    return now.astimezone(KST).date()


def parse_date_list(items):
    """
    날짜 목록을 해석한다. 반환: (정렬·중복 제거한 date 리스트, 해석하지 못한 항목 리스트).

    `items` 는 문자열 목록이거나 쉼표로 구분한 문자열 하나다. 허용 형식은 엄격히 `YYYY-MM-DD`(ASCII 숫자)뿐이다 —
    `20261224`·`2026/12/24`·`2026-1-24` 는 해석하지 못한 항목이다. 공백뿐인 항목은 무시한다(끝 쉼표 허용).
    문자열이 아닌 항목과 순회할 수 없는 입력도 해석하지 못한 항목이다(예외를 올리지 않는다).
    """
    if items is None:
        return [], []
    if isinstance(items, str):
        items = items.split(",")
    try:
        items = list(items)
    except TypeError:
        return [], [type(items).__name__]
    dates = set()
    invalid = []
    for item in items:
        if not isinstance(item, str):
            invalid.append(repr(item)[:30])
            continue
        text = item.strip()
        if not text:
            continue
        if _ISO_DATE.fullmatch(text) is None:
            invalid.append(text[:30])
            continue
        try:
            dates.add(date.fromisoformat(text))
        except ValueError:
            invalid.append(text[:30])
    return sorted(dates), invalid


_DECIMAL = re.compile(r"[0-9]+(\.[0-9]+)?")
_INTEGER = re.compile(r"[0-9]{1,6}")


def parse_positive_float(raw):
    """
    환경변수 문자열 → 유한한 양의 float. 비었거나 형식이 틀리면 None 이다.
    허용 형식은 ASCII 숫자와 소수점뿐이다(`25`, `25.5`) — 부호·지수·전각 숫자·`nan`·`inf` 는 받지 않는다. 0 은 받지 않는다.
    """
    if not isinstance(raw, str):
        return None
    text = raw.strip()
    if _DECIMAL.fullmatch(text) is None:
        return None
    value = float(text)
    return value if math.isfinite(value) and value > 0 else None


def parse_positive_int(raw):
    """환경변수 문자열 → 1 이상의 정수(ASCII 숫자만, 최대 6자리). 비었거나 형식이 틀리면 None 이다."""
    if not isinstance(raw, str):
        return None
    text = raw.strip()
    if _INTEGER.fullmatch(text) is None:
        return None
    value = int(text)
    return value if value >= 1 else None


def _is_real(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _positive_finite(x):
    if not _is_real(x):
        return False
    try:
        return math.isfinite(x) and x > 0
    except OverflowError:
        return False


def _nonnegative_finite(x):
    if not _is_real(x):
        return False
    try:
        return math.isfinite(x) and x >= 0
    except OverflowError:
        return False


def event_block(enabled, items, today):
    """
    이벤트 차단일 필터. 켜져 있고 오늘(KST 달력일)이 차단일이면 `FilterBlock`, 아니면 `None`.

    켜져 있는데 목록이 비었거나, 해석할 수 없는 항목이 있거나, 오늘 날짜가 `date` 가 아니면 **차단**한다(설정 오류를
    조용히 통과시키지 않는다). `today` 는 `kst_date()` 의 결과를 넘긴다.
    """
    if not enabled:
        return None
    if type(today) is not date:
        return FilterBlock(models.HOLD_EVENT_FILTER, "오늘 날짜(KST)가 올바르지 않아 판단할 수 없습니다")
    dates, invalid = parse_date_list(items)
    if invalid:
        return FilterBlock(models.HOLD_EVENT_FILTER,
                           f"차단일 목록에 해석할 수 없는 항목이 {len(invalid)}개 있습니다")
    if not dates:
        return FilterBlock(models.HOLD_EVENT_FILTER, "이벤트 필터가 켜져 있는데 차단일 목록이 비어 있습니다")
    if today in dates:
        return FilterBlock(models.HOLD_EVENT_FILTER, f"이벤트 차단일입니다({today.isoformat()})")
    return None


def vix_block(enabled, observation, today, entry_max, max_age_days):
    """
    VIX 필터. 켜져 있을 때만 판단한다. 값이 `entry_max` 를 **넘으면** `HOLD_VIX_FILTER`(같으면 통과),
    값이 없거나 오래됐거나(관측일이 `max_age_days` 보다 이전) 미래이거나 이상하면 `HOLD_VIX_UNAVAILABLE` 이다.
    설정(`entry_max`·`max_age_days`)이 올바르지 않아도 `HOLD_VIX_UNAVAILABLE` 이다. 오래됨 판정이 상한 판정보다 먼저다.

    `observation` 은 `VixObservation`, `today` 는 `kst_date()` 의 결과, `max_age_days` 는 달력일 수다.
    """
    if not enabled:
        return None
    if type(today) is not date:
        return FilterBlock(models.HOLD_VIX_UNAVAILABLE, "오늘 날짜(KST)가 올바르지 않아 VIX 를 판단할 수 없습니다")
    if not _positive_finite(entry_max) or not _nonnegative_finite(max_age_days):
        return FilterBlock(models.HOLD_VIX_UNAVAILABLE, "VIX 필터 설정(상한·허용 나이)이 올바르지 않습니다")
    if not isinstance(observation, VixObservation):
        return FilterBlock(models.HOLD_VIX_UNAVAILABLE, "VIX 값을 얻지 못했습니다")
    day, value = observation.day, observation.value
    if type(day) is not date or not _positive_finite(value):
        return FilterBlock(models.HOLD_VIX_UNAVAILABLE, "VIX 관측값이 올바르지 않습니다")
    age = (today - day).days
    if age < 0:
        return FilterBlock(models.HOLD_VIX_UNAVAILABLE, f"VIX 관측일({day.isoformat()})이 오늘(KST)보다 미래입니다")
    if age > max_age_days:
        return FilterBlock(models.HOLD_VIX_UNAVAILABLE,
                           f"VIX 관측일({day.isoformat()})이 {age}일 지났습니다(허용 {max_age_days:g}일)")
    if value > entry_max:
        return FilterBlock(models.HOLD_VIX_FILTER,
                           f"VIX {value:g} > 상한 {entry_max:g} (관측 {day.isoformat()})")
    return None
