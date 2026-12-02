"""
T11a: 국내 일봉 갱신 명령(`bars_update`).
  - 원주가(FID_ORG_ADJ_PRC=1)로 요청하고, 겹치는 날짜의 종가가 하나라도 다르면 아무것도 쓰지 않는다
  - 새 봉은 기존 일봉의 마지막 날짜 뒤에만 붙고, 빠진 거래일·거래일이 아닌 날의 봉·오늘의 봉은 쓰지 않는다
  - 조회만 한다(주문·DB 없음), 모의 모드에서만 실행한다, 응답 본문·예외 문구를 출력하지 않는다
실제 API 는 호출하지 않는다(request_read 를 가짜로 바꾼다). 달력은 "평일 = 거래일"로 고정한다.
"""
import ast
import json
from datetime import date, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import pytest

import bars_update
import config
import history
import market_calendar

ROOT = Path(__file__).resolve().parent.parent
KST = ZoneInfo("Asia/Seoul")
SYMBOL = "379800"


@pytest.fixture(autouse=True)
def _weekday_calendar(monkeypatch):
    """달력 의존을 없앤다: 평일만 거래일."""
    monkeypatch.setattr(market_calendar, "is_session_day", lambda market, day: day.weekday() < 5)


# ── 시험 데이터 ───────────────────────────────────────────

def _weekdays(start, n):
    out, d = [], start
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


ALL_DAYS = _weekdays(date(2026, 1, 5), 50)     # 2026-01-05(월) 부터 평일 50개. [40] = 2026-03-02(월)
TODAY = date(2026, 3, 3)                       # 화요일 — 직전 거래일은 [40]
NOW = datetime(2026, 3, 3, 10, 0, tzinfo=KST)


def _close(i):
    return 20000 + i * 10        # 날짜마다 다른 값 — 겹침 검증이 날짜를 구분하게 한다


def _row(day, i, **over):
    c = _close(i)
    row = {"stck_bsop_date": day.strftime("%Y%m%d"), "stck_clpr": str(c), "stck_oprc": str(c - 5),
           "stck_hgpr": str(c + 20), "stck_lwpr": str(c - 20), "acml_vol": str(1000 + i),
           "acml_tr_pbmn": "123", "flng_cls_code": "00", "prtt_rate": "0.00", "mod_yn": "N",
           "prdy_vrss_sign": "3", "prdy_vrss": "0", "revl_issu_reas": ""}
    row.update(over)
    return row


def _existing(n=40):
    return [{"date": d.isoformat(), "open": float(_close(i) - 5), "high": float(_close(i) + 20),
             "low": float(_close(i) - 20), "close": float(_close(i)), "volume": float(1000 + i)}
            for i, d in enumerate(ALL_DAYS[:n])]


def _fetched(lo, hi, over=None):
    over = over or {}
    rows = [_row(ALL_DAYS[i], i, **over.get(i, {})) for i in range(lo, hi)]
    return bars_update.rows_to_bars(rows)


def _plan(existing, fetched, today=TODAY, **kw):
    return bars_update.plan_update(existing, fetched, today=today, **kw)


# ── rows_to_bars ──────────────────────────────────────────

def test_rows_to_bars_maps_every_documented_field_and_sorts_ascending():
    bars = bars_update.rows_to_bars([_row(ALL_DAYS[1], 1), _row(ALL_DAYS[0], 0)])     # 최신순으로 와도
    assert [b["date"] for b in bars] == [ALL_DAYS[0], ALL_DAYS[1]]
    b = bars[0]
    assert (b["open"], b["high"], b["low"], b["close"], b["volume"]) == (19995, 20020, 19980, 20000, 1000)
    assert b["lock"] == "00" and b["prtt_rate"] == "0.00"


def test_lock_code_and_rate_are_kept_exactly_as_received():
    (b,) = bars_update.rows_to_bars([_row(ALL_DAYS[0], 0, flng_cls_code="03", prtt_rate="0.9951")])
    assert (b["lock"], b["prtt_rate"]) == ("03", "0.9951")


def test_missing_lock_fields_mean_no_lock():
    row = _row(ALL_DAYS[0], 0)
    del row["flng_cls_code"], row["prtt_rate"]
    (b,) = bars_update.rows_to_bars([row])
    assert b["lock"] == "00" and b["prtt_rate"] is None


@pytest.mark.parametrize("key", list(bars_update.REQUIRED_KEYS))
def test_a_missing_required_key_is_rejected(key):
    row = _row(ALL_DAYS[0], 0)
    del row[key]
    with pytest.raises(bars_update.RowError):
        bars_update.rows_to_bars([row])


@pytest.mark.parametrize("key", ["stck_clpr", "stck_oprc", "stck_hgpr", "stck_lwpr", "acml_vol"])
@pytest.mark.parametrize("bad", ["", "abc", "21,990", "21990.5", None])
def test_values_that_are_not_integer_strings_are_rejected(key, bad):
    with pytest.raises(bars_update.RowError):
        bars_update.rows_to_bars([_row(ALL_DAYS[0], 0, **{key: bad})])


@pytest.mark.parametrize("bad", ["2026-03-02", "20261340", "2026030", "", None, 20260302])
def test_a_bad_date_is_rejected(bad):
    with pytest.raises(bars_update.RowError):
        bars_update.rows_to_bars([_row(ALL_DAYS[0], 0, stck_bsop_date=bad)])


@pytest.mark.parametrize("over", [
    {"stck_lwpr": "20100"},     # 저가 > 종가
    {"stck_hgpr": "19900"},     # 고가 < 시가
    {"stck_oprc": "0"},         # 가격 0
    {"stck_clpr": "0"},
])
def test_inconsistent_prices_are_rejected(over):
    with pytest.raises(bars_update.RowError):
        bars_update.rows_to_bars([_row(ALL_DAYS[0], 0, **over)])


def test_duplicate_dates_and_malformed_containers_are_rejected():
    with pytest.raises(bars_update.RowError):
        bars_update.rows_to_bars([_row(ALL_DAYS[0], 0), _row(ALL_DAYS[0], 0)])
    with pytest.raises(bars_update.RowError):
        bars_update.rows_to_bars(["not a dict"])
    with pytest.raises(bars_update.RowError):
        bars_update.rows_to_bars({"a": 1})


# ── plan_update ───────────────────────────────────────────

def test_matching_overlap_appends_only_the_new_session():
    plan = _plan(_existing(), _fetched(15, 41))
    assert plan.ok, plan.errors
    assert plan.overlap == 25 and plan.excluded_today == 0
    assert [b["date"] for b in plan.new_bars] == [ALL_DAYS[40]]     # 주말(02-28, 03-01)은 빠져도 정상
    assert plan.warnings == []


def test_one_different_close_in_the_overlap_blocks_everything():
    plan = _plan(_existing(), _fetched(15, 41, over={30: {"stck_clpr": str(_close(30) + 1)}}))
    assert not plan.ok
    assert plan.close_mismatches == [(ALL_DAYS[30].isoformat(), float(_close(30)), _close(30) + 1)]


@pytest.mark.parametrize("lo,ok", [(20, True), (21, False)])
def test_overlap_must_reach_the_minimum(lo, ok):
    plan = _plan(_existing(), _fetched(lo, 41))
    assert plan.ok is ok
    assert plan.overlap == 40 - lo


def test_a_missing_session_between_the_cache_and_the_new_bars_blocks():
    fetched = bars_update.rows_to_bars([_row(ALL_DAYS[i], i) for i in list(range(15, 40)) + [41]])   # [40] 이 빠짐
    plan = _plan(_existing(), fetched, today=date(2026, 3, 4))
    assert not plan.ok
    assert any(ALL_DAYS[40].isoformat() in e and "빠진" in e for e in plan.errors)


def test_a_bar_on_a_non_session_day_is_rejected():
    saturday = date(2026, 3, 7)
    fetched = _fetched(15, 40) + bars_update.rows_to_bars([_row(saturday, 45)])
    plan = _plan(_existing(), fetched, today=date(2026, 3, 9))
    assert not plan.ok
    assert any("거래일이 아닌" in e for e in plan.errors)


def test_todays_and_future_bars_are_never_used():
    fetched = _fetched(15, 41) + _fetched(41, 43)      # [41] = 오늘(03-03), [42] = 내일
    plan = _plan(_existing(), fetched)
    assert plan.ok
    assert [b["date"] for b in plan.new_bars] == [ALL_DAYS[40]]
    assert plan.excluded_today == 2


def test_bars_older_than_the_cache_are_ignored():
    plan = _plan(_existing()[10:], _fetched(0, 41))
    assert plan.ok, plan.errors
    assert plan.overlap == 30 and [b["date"] for b in plan.new_bars] == [ALL_DAYS[40]]


def test_a_date_inside_the_cache_range_but_missing_from_it_is_an_error():
    existing = [b for b in _existing() if b["date"] != ALL_DAYS[20].isoformat()]
    plan = _plan(existing, _fetched(15, 41))
    assert not plan.ok
    assert any(ALL_DAYS[20].isoformat() in e for e in plan.errors)


@pytest.mark.parametrize("key,value", [("stck_oprc", "{o}"), ("stck_hgpr", "{h}"), ("stck_lwpr", "{l}"), ("acml_vol", "9")])
def test_differences_other_than_the_close_are_counted_but_do_not_block(key, value):
    c = _close(30)
    value = value.format(o=c - 4, h=c + 21, l=c - 21)
    plan = _plan(_existing(), _fetched(15, 41, over={30: {key: value}}))
    assert plan.ok and plan.other_diffs == 1 and plan.close_mismatches == []


def test_lock_days_are_collected_in_the_overlap_and_among_new_bars():
    fetched = _fetched(15, 41, over={30: {"flng_cls_code": "03", "prtt_rate": "0.9951"},
                                    40: {"flng_cls_code": "05", "prtt_rate": "0.9950"}})
    plan = _plan(_existing(), fetched)
    assert plan.ok
    assert plan.locks == [
        {"date": ALL_DAYS[30].isoformat(), "flng_cls_code": "03", "prtt_rate": "0.9951"},
        {"date": ALL_DAYS[40].isoformat(), "flng_cls_code": "05", "prtt_rate": "0.9950"},
    ]


def test_a_lock_on_an_excluded_todays_bar_is_not_recorded():
    fetched = _fetched(15, 41) + _fetched(41, 42, over={41: {"flng_cls_code": "03"}})
    assert _plan(_existing(), fetched).locks == []


def test_a_response_without_the_latest_session_warns_but_does_not_block():
    plan = _plan(_existing(), _fetched(15, 40), today=date(2026, 3, 4))    # 직전 거래일은 03-03 인데 02-27 까지만 옴
    assert plan.ok and plan.new_bars == []
    assert plan.warnings and "03-03" in plan.warnings[0]


def test_an_empty_cache_is_an_error():
    assert not _plan([], _fetched(0, 5)).ok


# ── build_meta ────────────────────────────────────────────

def _plan_with_new(locks=None):
    plan = _plan(_existing(), _fetched(15, 41))
    plan.locks = locks or []
    return plan


def test_meta_records_raw_prices_and_keeps_existing_keys():
    old = {"source": "krx-data-system-csv", "adjusted": None, "basis_adjustments": [{"date": "2026-01-29", "drop_krw": 115}]}
    meta = bars_update.build_meta(old, _plan_with_new(), now=NOW)
    assert meta["adjusted"] is False
    assert meta["basis_adjustments"] == old["basis_adjustments"] and meta["source"] == "krx-data-system-csv"
    assert meta["sources"] == ["krx-data-system-csv", "kis-inquire-daily-itemchartprice"]
    assert meta["kis_updates"] == [{"at": "2026-03-03T10:00:00+09:00", "added": 1,
                                    "first": ALL_DAYS[40].isoformat(), "last": ALL_DAYS[40].isoformat()}]
    assert old["adjusted"] is None, "입력 메타를 바꾸면 안 된다"


def test_meta_does_not_duplicate_the_source_and_keeps_only_recent_updates():
    old = {"sources": ["krx-data-system-csv", "kis-inquire-daily-itemchartprice"],
           "kis_updates": [{"at": str(i), "added": 1, "first": "a", "last": "b"} for i in range(25)]}
    meta = bars_update.build_meta(old, _plan_with_new(), now=NOW)
    assert meta["sources"].count("kis-inquire-daily-itemchartprice") == 1
    assert len(meta["kis_updates"]) == 20 and meta["kis_updates"][-1]["added"] == 1


def test_meta_merges_lock_days_by_date_in_order():
    old = {"kis_lock_days": [{"date": "2026-01-29", "flng_cls_code": "03", "prtt_rate": "x"}]}
    new = [{"date": "2026-01-29", "flng_cls_code": "03", "prtt_rate": "y"},
           {"date": "2025-10-30", "flng_cls_code": "05", "prtt_rate": "z"}]
    meta = bars_update.build_meta(old, _plan_with_new(new), now=NOW)
    assert meta["kis_lock_days"] == [new[1], new[0]]


# ── fetch_rows ────────────────────────────────────────────

class _Resp:
    def __init__(self, data=None, status=200, bad_json=False):
        self.status_code, self._data, self._bad = status, data, bad_json

    def json(self):
        if self._bad:
            raise ValueError("not json")
        return self._data


def _patch_request(monkeypatch, resp=None, exc=None):
    calls = []

    def fake(method, url, tr_id, **kwargs):
        calls.append((method, url, tr_id, kwargs))
        if exc is not None:
            raise exc
        return resp

    monkeypatch.setattr(bars_update, "request_read", fake)
    return calls


def test_fetch_requests_raw_prices_with_the_documented_parameters(monkeypatch):
    calls = _patch_request(monkeypatch, _Resp({"rt_cd": "0", "output2": [_row(ALL_DAYS[0], 0)]}))
    rows = bars_update.fetch_rows(SYMBOL, date(2026, 1, 5), date(2026, 3, 2))
    assert len(rows) == 1 and len(calls) == 1
    method, url, tr_id, kwargs = calls[0]
    assert (method, tr_id) == ("GET", "FHKST03010100")
    assert url == config.KIS_BASE_URL + "/uapi/domestic-stock/v1/quotations/inquire-daily-itemchartprice"
    assert kwargs == {"params": {
        "FID_COND_MRKT_DIV_CODE": "J", "FID_INPUT_ISCD": SYMBOL,
        "FID_INPUT_DATE_1": "20260105", "FID_INPUT_DATE_2": "20260302",
        "FID_PERIOD_DIV_CODE": "D", "FID_ORG_ADJ_PRC": "1",
    }}


def test_a_response_without_rt_cd_is_accepted_when_output2_is_valid(monkeypatch):
    _patch_request(monkeypatch, _Resp({"output2": [_row(ALL_DAYS[0], 0)]}))
    assert len(bars_update.fetch_rows(SYMBOL, date(2026, 1, 5), date(2026, 3, 2))) == 1


_OK_ROWS = [_row(ALL_DAYS[0], 0)]


@pytest.mark.parametrize("resp", [
    _Resp({"rt_cd": "0", "output2": _OK_ROWS}, status=500),
    _Resp(bad_json=True),
    _Resp([1, 2]),
    _Resp({"rt_cd": "1", "msg_cd": "EGW00123", "output2": _OK_ROWS}),
    _Resp({"rt_cd": "0"}),
    _Resp({"rt_cd": "0", "output2": []}),
    _Resp({"rt_cd": "0", "output2": "x"}),
], ids=["http500", "not_json", "not_object", "rt_cd_1", "no_output2", "empty_output2", "output2_not_list"])
def test_bad_responses_raise_fetch_error(monkeypatch, resp):
    _patch_request(monkeypatch, resp)
    with pytest.raises(bars_update.FetchError):
        bars_update.fetch_rows(SYMBOL, date(2026, 1, 5), date(2026, 3, 2))


def test_a_request_exception_text_is_not_leaked(monkeypatch):
    _patch_request(monkeypatch, exc=RuntimeError("SECRET-URL-TOKEN-123"))
    with pytest.raises(bars_update.FetchError) as info:
        bars_update.fetch_rows(SYMBOL, date(2026, 1, 5), date(2026, 3, 2))
    assert "SECRET-URL-TOKEN-123" not in str(info.value)


# ── CLI (main) ────────────────────────────────────────────

@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setattr(history, "BARS_DIR", tmp_path / "bars")
    monkeypatch.setattr(config, "IS_MOCK", True)
    old_meta = {"source": "krx-data-system-csv", "adjusted": None,
                "basis_adjustments": [{"date": "2026-01-29", "drop_krw": 115}]}
    history.save_bars(SYMBOL, [{"date": b["date"], "open": int(b["open"]), "high": int(b["high"]), "low": int(b["low"]),
                                "close": int(b["close"]), "volume": int(b["volume"])} for b in _existing()], old_meta)
    path = history._bars_path(SYMBOL)
    return SimpleNamespace(path=path, bytes=path.read_bytes(), dir=path.parent)


def _serve(monkeypatch, lo=15, hi=41, over=None):
    over = over or {}
    rows = [_row(ALL_DAYS[i], i, **over.get(i, {})) for i in range(hi - 1, lo - 1, -1)]    # 최신순
    return _patch_request(monkeypatch, _Resp({"rt_cd": "0", "output2": rows}))


def _backups(env):
    return sorted(p.name for p in env.dir.iterdir() if ".bak-" in p.name)


def test_preview_does_not_write_anything(env, monkeypatch, capsys):
    calls = _serve(monkeypatch)
    assert bars_update.main([], now=NOW) == 0
    out = capsys.readouterr().out
    assert "미리보기" in out and "새 봉 1개" in out and len(calls) == 1
    assert env.path.read_bytes() == env.bytes and _backups(env) == []
    assert history.load_meta(SYMBOL)["adjusted"] is None


def test_write_appends_new_bars_and_records_the_provenance(env, monkeypatch, capsys):
    _serve(monkeypatch, over={40: {"flng_cls_code": "03", "prtt_rate": "0.9951"}})
    assert bars_update.main(["--write"], now=NOW) == 0
    out = capsys.readouterr().out
    assert "저장 완료" in out and "락 구분 표시" in out
    after = history.load_bars(SYMBOL)
    assert len(after) == 41 and after[-1]["date"] == ALL_DAYS[40].isoformat() and after[-1]["close"] == float(_close(40))
    assert [b["close"] for b in after[:40]] == [float(_close(i)) for i in range(40)]
    meta = history.load_meta(SYMBOL)
    assert meta["adjusted"] is False and meta["rows"] == 41 and meta["max_date"] == ALL_DAYS[40].isoformat()
    assert meta["basis_adjustments"] == [{"date": "2026-01-29", "drop_krw": 115}]
    assert meta["kis_lock_days"] == [{"date": ALL_DAYS[40].isoformat(), "flng_cls_code": "03", "prtt_rate": "0.9951"}]
    assert len(meta["kis_updates"]) == 1 and "kis-inquire-daily-itemchartprice" in meta["sources"]
    (name,) = _backups(env)
    assert (env.dir / name).read_bytes() == env.bytes, "백업이 저장 전 파일과 다르다"


def test_refuses_outside_mock_mode_without_calling_the_api(env, monkeypatch, capsys):
    monkeypatch.setattr(config, "IS_MOCK", False)
    calls = _serve(monkeypatch)
    assert bars_update.main(["--write"], now=NOW) == 1
    assert calls == [] and env.path.read_bytes() == env.bytes and _backups(env) == []
    assert "모의" in capsys.readouterr().out


def test_a_different_close_in_the_overlap_writes_nothing(env, monkeypatch, capsys):
    _serve(monkeypatch, over={30: {"stck_clpr": str(_close(30) + 1)}})
    assert bars_update.main(["--write"], now=NOW) == 1
    assert "아무것도 쓰지 않았습니다" in capsys.readouterr().out
    assert env.path.read_bytes() == env.bytes and _backups(env) == []


def test_without_an_existing_cache_nothing_is_requested(env, monkeypatch, capsys):
    calls = _serve(monkeypatch)
    assert bars_update.main(["--symbol", "111111"], now=NOW) == 1
    assert calls == [] and "기존 일봉이 없습니다" in capsys.readouterr().out


def test_when_already_up_to_date_nothing_is_written_even_with_write(env, monkeypatch, capsys):
    _serve(monkeypatch, lo=15, hi=40)
    assert bars_update.main(["--write"], now=NOW) == 0
    assert "이미 최신" in capsys.readouterr().out
    assert env.path.read_bytes() == env.bytes and _backups(env) == []


def test_todays_bar_returned_by_the_server_is_not_written(env, monkeypatch):
    _serve(monkeypatch, lo=15, hi=42)          # [41] = 오늘(03-03)
    assert bars_update.main(["--write"], now=NOW) == 0
    assert [b["date"] for b in history.load_bars(SYMBOL)][-1] == ALL_DAYS[40].isoformat()


def test_a_failed_request_writes_nothing(env, monkeypatch, capsys):
    _patch_request(monkeypatch, _Resp({"rt_cd": "0", "output2": [_row(ALL_DAYS[0], 0)]}, status=500))
    assert bars_update.main(["--write"], now=NOW) == 1
    assert "HTTP 500" in capsys.readouterr().out
    assert env.path.read_bytes() == env.bytes and _backups(env) == []


def test_a_malformed_row_writes_nothing(env, monkeypatch, capsys):
    _serve(monkeypatch, over={30: {"stck_clpr": "abc"}})
    assert bars_update.main(["--write"], now=NOW) == 1
    assert env.path.read_bytes() == env.bytes and _backups(env) == []


def test_a_naive_now_is_refused(env, monkeypatch):
    calls = _serve(monkeypatch)
    assert bars_update.main([], now=datetime(2026, 3, 3, 10, 0)) == 1
    assert calls == []


@pytest.mark.parametrize("days", ["10", "29", "201", "300"])
def test_days_outside_the_allowed_range_are_refused(env, monkeypatch, days):
    calls = _serve(monkeypatch)
    assert bars_update.main(["--days", days], now=NOW) == 1
    assert calls == []


def test_the_request_window_ends_the_day_before_today(env, monkeypatch):
    calls = _serve(monkeypatch)
    assert bars_update.main(["--days", "140"], now=NOW) == 0
    params = calls[0][3]["params"]
    assert params["FID_INPUT_DATE_2"] == "20260302"
    assert params["FID_INPUT_DATE_1"] == (date(2026, 3, 2) - timedelta(days=140)).strftime("%Y%m%d")
    assert params["FID_INPUT_ISCD"] == SYMBOL


def test_hitting_the_row_limit_is_reported(env, monkeypatch, capsys):
    monkeypatch.setattr(bars_update, "MAX_ROWS", 26)
    _serve(monkeypatch, lo=15, hi=41)          # 26행
    assert bars_update.main([], now=NOW) == 0
    assert "상한" in capsys.readouterr().out


def test_a_write_that_did_not_land_is_reported_as_a_failure(env, monkeypatch, capsys):
    _serve(monkeypatch)
    monkeypatch.setattr(history, "update_from_rows", lambda *a, **k: 0)     # 저장이 일어나지 않은 상태
    assert bars_update.main(["--write"], now=NOW) == 1
    assert "저장 뒤 검증 실패" in capsys.readouterr().out


def test_verification_notices_a_changed_existing_bar_and_a_wrong_meta(env, monkeypatch):
    _serve(monkeypatch)
    assert bars_update.main(["--write"], now=NOW) == 0
    existing = history.load_bars(SYMBOL)[:-1]
    plan = _plan(_existing(), _fetched(15, 41))
    assert bars_update._verify_written(SYMBOL, existing, plan, TODAY) == []
    tampered = [dict(b) for b in existing]
    tampered[3]["close"] += 1
    assert any("기존 일봉" in p for p in bars_update._verify_written(SYMBOL, tampered, plan, TODAY))
    meta = history.load_meta(SYMBOL)
    meta["adjusted"] = True
    history._meta_path(SYMBOL).write_text(json.dumps(meta), encoding="utf-8")
    assert any("adjusted" in p for p in bars_update._verify_written(SYMBOL, existing, plan, TODAY))


# ── 소스 구조 ─────────────────────────────────────────────

def _module_imports():
    tree = ast.parse((ROOT / "bars_update.py").read_text(encoding="utf-8"))
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            names.add(node.module + "::" + ",".join(sorted(a.name for a in node.names)))
    return names


def test_the_tool_only_reads_and_never_touches_orders_or_the_db():
    assert _module_imports() == {
        "argparse", "re", "shutil", "sys", "dataclasses::dataclass,field", "datetime::date,datetime,timedelta",
        "zoneinfo::ZoneInfo", "config", "history", "market_calendar", "errfmt::exc_summary",
        "kis_overseas::request_read",
    }
    src = (ROOT / "bars_update.py").read_text(encoding="utf-8")
    for banned in ("send_order", "request_order", "_submit_order", "order_body", "import db", "import trader",
                   "import requests", "date.today(", "datetime.now()"):
        assert banned not in src, f"bars_update.py 에 {banned} 가 있다"


def test_the_stale_unimplemented_claim_is_gone_from_the_history_docstring():
    src = (ROOT / "history.py").read_text(encoding="utf-8")
    assert "공식 샘플에서 확인하지 못했다(`output2`" not in src
    assert "bars_update" in src


def test_error_messages_contain_no_response_values():
    """
    tests/test_exc_leak_scan.py 의 SAFE_HANDLER_TYPES 에 FetchError·RowError 를 넣은 근거를 고정한다:
    RowError 의 메시지에는 받은 값이 들어가지 않는다(행 인덱스와 필드 이름뿐).
    """
    secret = "SECRET-VALUE-123"
    for key in ["stck_clpr", "stck_oprc", "stck_hgpr", "stck_lwpr", "acml_vol", "stck_bsop_date"]:
        with pytest.raises(bars_update.RowError) as info:
            bars_update.rows_to_bars([_row(ALL_DAYS[0], 0, **{key: secret})])
        assert secret not in str(info.value), key
