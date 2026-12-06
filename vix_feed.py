"""
T10b: FRED(VIXCLS) 에서 최신 VIX 한 건을 받는 조회 모듈. **네트워크는 이 모듈에서만 쓴다.**

`parse_fred_csv` 는 응답 본문만 해석하는 순수 함수이고(형식이 어긋나면 `VixFeedError`), `fetch_latest_vix` 는 요청 한 번과 해석이다.
실패는 예외로 올린다 — 호출부(`trader`)가 그 사이클의 신규 매수만 보류하고 청산은 계속한다. 재시도하지 않는다(다음 사이클이 재시도다).
예외 메시지는 우리가 만든 고정 문구이고 요청·응답 내용을 담지 않는다. 로그에는 `errfmt.exc_summary` 로 타입만 남긴다.

FRED 응답은 `observation_date,VIXCLS` 헤더 뒤에 `YYYY-MM-DD,값` 행이 날짜 오름차순으로 이어지고, 결측(휴장일 등)은 `.` 로 온다.
마지막 유효 행의 (관측일, 값)을 돌려주며, 그 행의 날짜가 바로 앞 행보다 늦지 않으면(순서가 깨졌으면) 믿지 않는다.
관측일이 얼마나 묵었는지·값이 상한을 넘는지는 이 모듈이 판단하지 않는다(`entry_filters.vix_block`).
"""
import math
import re
from datetime import date

import requests

import entry_filters

FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=VIXCLS"
TIMEOUT_SEC = 5
_USER_AGENT = "Mozilla/5.0 (compatible; snowball-bot/1.0)"
_HEADER = "observation_date,VIXCLS"
_ROW = re.compile(r"([0-9]{4}-[0-9]{2}-[0-9]{2}),([^,]*)")
_NUMBER = re.compile(r"[0-9]+(\.[0-9]+)?")


class VixFeedError(Exception):
    """VIX 를 받지 못했거나 응답 형식을 믿을 수 없다."""


def _row_date(line):
    """행의 날짜(date). 형식이 어긋나면 VixFeedError."""
    m = _ROW.fullmatch(line)
    if m is None:
        raise VixFeedError("관측 행 형식이 올바르지 않습니다")
    try:
        return date.fromisoformat(m.group(1))
    except ValueError:
        raise VixFeedError("관측일이 올바르지 않습니다") from None


def parse_fred_csv(text):
    """FRED CSV 본문 → `entry_filters.VixObservation`(마지막 유효 관측). 형식이 어긋나면 `VixFeedError`."""
    if not isinstance(text, str):
        raise VixFeedError("응답 본문이 문자열이 아닙니다")
    lines = [line.strip() for line in text.strip().splitlines()]
    if not lines or lines[0] != _HEADER:
        raise VixFeedError("응답 헤더가 예상과 다릅니다")
    rows = lines[1:]
    for i in range(len(rows) - 1, -1, -1):
        line = rows[i]
        if not line:
            continue
        day = _row_date(line)
        raw = _ROW.fullmatch(line).group(2).strip()
        if raw in (".", ""):
            continue                      # 결측(휴장일 등)은 건너뛴다
        if _NUMBER.fullmatch(raw) is None:
            raise VixFeedError("관측값 형식이 올바르지 않습니다")
        value = float(raw)
        if not (math.isfinite(value) and value > 0):
            raise VixFeedError("관측값이 올바르지 않습니다")
        if i > 0 and rows[i - 1] and _row_date(rows[i - 1]) >= day:
            raise VixFeedError("관측일 순서가 올바르지 않습니다")
        return entry_filters.VixObservation(day, value)
    raise VixFeedError("유효한 관측값이 없습니다")


def fetch_latest_vix(get=None):
    """
    FRED 에서 최신 VIX 한 건을 받아 돌려준다. 요청은 한 번이고 재시도하지 않는다.
    HTTP 오류·연결 실패·형식 오류는 예외로 올린다. `get` 은 시험이 가짜 요청 함수를 넣는 자리다.
    """
    get = get or requests.get
    resp = get(FRED_URL, timeout=TIMEOUT_SEC, headers={"User-Agent": _USER_AGENT})
    resp.raise_for_status()
    return parse_fred_csv(resp.text)
