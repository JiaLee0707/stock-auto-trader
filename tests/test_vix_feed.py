"""
T10b-4a: vix_feed — FRED VIXCLS CSV 해석과 조회.

응답 본문 해석은 순수 함수라 문자열만으로 시험하고, 조회는 가짜 요청 함수를 넣어 시험한다 — 실제 네트워크는 쓰지 않는다.
형식이 어긋나면 값을 지어내지 않고 예외를 올려야 한다(호출부가 그 사이클의 신규 매수만 보류한다).
"""
import ast
from datetime import date
from pathlib import Path

import pytest

import entry_filters
import vix_feed

ROOT = Path(__file__).resolve().parent.parent
OBS = entry_filters.VixObservation
HEADER = "observation_date,VIXCLS"

# 2026-12-04 16:21 KST 에 실제로 받은 응답의 끝부분(앞 행은 줄였다).
REAL_TAIL = "\n".join([HEADER, "1990-01-02,17.24", "2026-11-27,23.81", "2026-11-30,21.96", "2026-12-01,19.26", "2026-12-02,18.38"])


def _csv(*rows, header=HEADER):
    return "\n".join([header, *rows]) + "\n"


# ── parse_fred_csv ────────────────────────────────────────

def test_parse_returns_the_last_row_of_a_real_response():
    assert vix_feed.parse_fred_csv(REAL_TAIL) == OBS(date(2026, 12, 2), 18.38)


def test_parse_skips_missing_values_at_the_end():
    text = _csv("2026-12-01,19.26", "2026-12-02,.", "2026-12-03,")
    assert vix_feed.parse_fred_csv(text) == OBS(date(2026, 12, 1), 19.26)


def test_parse_ignores_blank_lines_and_surrounding_whitespace():
    text = "\n\n" + HEADER + "\r\n2026-12-01,19.26\r\n\r\n 2026-12-02,18.38 \r\n\r\n"
    assert vix_feed.parse_fred_csv(text) == OBS(date(2026, 12, 2), 18.38)


def test_parse_accepts_a_single_row():
    assert vix_feed.parse_fred_csv(_csv("2026-12-02,18.38")) == OBS(date(2026, 12, 2), 18.38)


@pytest.mark.parametrize("text", [
    "",
    "   \n",
    "date,value\n2026-12-02,18.38\n",
    "\ufeff" + HEADER + "\n2026-12-02,18.38\n",
    HEADER.lower() + "\n2026-12-02,18.38\n",
])
def test_parse_rejects_an_unexpected_header(text):
    with pytest.raises(vix_feed.VixFeedError):
        vix_feed.parse_fred_csv(text)


@pytest.mark.parametrize("row", [
    "2026-12-02",                 # 열이 하나
    "2026-12-02,18.38,extra",     # 열이 셋
    "2026/12/02,18.38",           # 날짜 형식
    "20261202,18.38",
    "2026-13-01,18.38",           # 없는 날짜
    "garbage",
])
def test_parse_rejects_a_malformed_last_row(row):
    with pytest.raises(vix_feed.VixFeedError):
        vix_feed.parse_fred_csv(_csv("2026-12-01,19.26", row))


@pytest.mark.parametrize("raw", ["nan", "inf", "-5", "0", "0.0", "1e2", "abc", "１８.３８", "18.", ".5", "18,38", "9" * 400])
def test_parse_rejects_a_bad_value(raw):
    with pytest.raises(vix_feed.VixFeedError):
        vix_feed.parse_fred_csv(_csv("2026-12-01,19.26", f"2026-12-02,{raw}"))


def test_parse_rejects_when_there_is_no_valid_observation():
    with pytest.raises(vix_feed.VixFeedError):
        vix_feed.parse_fred_csv(_csv("2026-12-01,.", "2026-12-02,."))
    with pytest.raises(vix_feed.VixFeedError):
        vix_feed.parse_fred_csv(_csv())


@pytest.mark.parametrize("rows", [
    ("2026-12-02,18.38", "2026-12-01,19.26"),      # 내림차순
    ("2026-12-02,18.38", "2026-12-02,19.26"),      # 같은 날 두 행
])
def test_parse_rejects_rows_that_are_not_in_ascending_order(rows):
    with pytest.raises(vix_feed.VixFeedError):
        vix_feed.parse_fred_csv(_csv(*rows))


@pytest.mark.parametrize("not_text", [None, 123, b"observation_date,VIXCLS\n2026-12-02,18.38\n", ["x"]])
def test_parse_rejects_a_non_string_body(not_text):
    with pytest.raises(vix_feed.VixFeedError):
        vix_feed.parse_fred_csv(not_text)


def test_error_messages_do_not_echo_the_response():
    secret_like = "AKIA-SECRET-LIKE-TOKEN"
    with pytest.raises(vix_feed.VixFeedError) as info:
        vix_feed.parse_fred_csv(_csv("2026-12-01,19.26", f"2026-12-02,{secret_like}"))
    assert secret_like not in str(info.value)
    with pytest.raises(vix_feed.VixFeedError) as info:
        vix_feed.parse_fred_csv(f"{secret_like}\n2026-12-02,18.38\n")
    assert secret_like not in str(info.value)


# ── fetch_latest_vix ──────────────────────────────────────

class _Resp:
    def __init__(self, text="", error=None):
        self.text = text
        self._error = error

    def raise_for_status(self):
        if self._error is not None:
            raise self._error


def test_fetch_requests_the_fred_url_once_with_a_timeout():
    calls = []

    def fake_get(url, **kwargs):
        calls.append((url, kwargs))
        return _Resp(REAL_TAIL)

    assert vix_feed.fetch_latest_vix(get=fake_get) == OBS(date(2026, 12, 2), 18.38)
    assert len(calls) == 1
    url, kwargs = calls[0]
    assert url == "https://fred.stlouisfed.org/graph/fredgraph.csv?id=VIXCLS"
    assert 0 < kwargs["timeout"] <= 10
    assert "User-Agent" in kwargs["headers"]


def test_fetch_raises_on_an_http_error_and_does_not_retry():
    calls = []

    def fake_get(url, **kwargs):
        calls.append(url)
        return _Resp("", error=RuntimeError("503"))

    with pytest.raises(RuntimeError):
        vix_feed.fetch_latest_vix(get=fake_get)
    assert len(calls) == 1


def test_fetch_propagates_connection_errors_and_does_not_retry():
    calls = []

    def fake_get(url, **kwargs):
        calls.append(url)
        raise ConnectionError("down")

    with pytest.raises(ConnectionError):
        vix_feed.fetch_latest_vix(get=fake_get)
    assert len(calls) == 1


def test_fetch_raises_on_a_malformed_body():
    with pytest.raises(vix_feed.VixFeedError):
        vix_feed.fetch_latest_vix(get=lambda url, **kw: _Resp("<html>error</html>"))


def test_fetch_defaults_to_requests_get(monkeypatch):
    seen = []
    monkeypatch.setattr(vix_feed.requests, "get", lambda url, **kw: seen.append(url) or _Resp(REAL_TAIL))
    assert vix_feed.fetch_latest_vix() == OBS(date(2026, 12, 2), 18.38)
    assert seen == [vix_feed.FRED_URL]


# ── 소스 규약 ─────────────────────────────────────────────

def _module_ast():
    return ast.parse((ROOT / "vix_feed.py").read_text(encoding="utf-8"))


def test_vix_feed_imports_only_expected_modules():
    allowed = {"math", "re", "datetime", "requests", "entry_filters"}
    found = set()
    for node in ast.walk(_module_ast()):
        if isinstance(node, ast.Import):
            found |= {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            found.add((node.module or "").split(".")[0])
    assert found <= allowed, sorted(found - allowed)


def test_vix_feed_does_not_read_clock_environment_or_files():
    banned = {"now", "today", "utcnow", "getenv", "open", "time", "sleep"}
    hits = set()
    for node in ast.walk(_module_ast()):
        if isinstance(node, ast.Call):
            func = node.func
            name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", None)
            if name in banned:
                hits.add(name)
        if isinstance(node, ast.Attribute) and node.attr == "environ":
            hits.add("environ")
    assert not hits, sorted(hits)
