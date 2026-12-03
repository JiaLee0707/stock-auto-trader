"""
T10a: AI 점수 격리.
  - 필터 기본값은 꺼짐이다
  - 분석 실패는 0점(= 필터 통과)이 아니라 None 이다. 수집·프롬프트·Gemini·응답 해석 어디서 실패해도 예외를 올리지 않는다
  - 모든 시도(실패 포함)가 ai_scores 에 남고, 기록 실패는 매매 사이클을 막지 않는다
실제 API 는 호출하지 않는다.
"""
import ast
import json
import logging
import sqlite3
from pathlib import Path
from types import SimpleNamespace

import pytest

import ai_analyzer
import config
import db
import main

ROOT = Path(__file__).resolve().parent.parent
SYMBOL, MARKET = "379800", "domestic"
SNAP = {"qqq_price": 401.5, "usd_krw": 1380.0, "vix": 17.2}


@pytest.fixture
def conn(tmp_path):
    c = db.open_db(tmp_path / "bot.db")
    yield c
    c.close()


# ── 설정 기본값 ───────────────────────────────────────────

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


def test_ai_filter_default_is_off():
    assert _config_default("AI_FILTER_ENABLED") == "false", "AI 점수 필터의 기본값이 꺼짐이 아니다"


def test_config_hash_reflects_the_ai_filter_flag(monkeypatch):
    monkeypatch.setattr(config, "AI_FILTER_ENABLED", False)
    off = db.config_hash()
    monkeypatch.setattr(config, "AI_FILTER_ENABLED", True)
    assert db.config_hash() != off, "필터 on/off 가 설정 지문에 반영되지 않는다"


# ── 분석기: 실패는 None ───────────────────────────────────

def _setup(monkeypatch, *, generate_returns='{"score": 30, "reason": "테스트 사유"}', client=True, raise_in=None):
    """분석기의 외부 의존(시세·뉴스·프롬프트·Gemini)을 가짜로 바꾸고, 불린 단계를 기록해 돌려준다."""
    raise_in = raise_in or {}
    calls = []

    def _step(name, value):
        def _fn(*args, **kwargs):
            calls.append(name)
            if name in raise_in:
                raise raise_in[name]
            return value
        return _fn

    monkeypatch.setattr(ai_analyzer, "_client", object() if client else None)
    monkeypatch.setattr(ai_analyzer, "collect_market_snapshot", _step("collect", dict(SNAP)))
    monkeypatch.setattr(ai_analyzer, "fetch_news_headlines", _step("fetch", ["h1", "h2", "h3"]))
    monkeypatch.setattr(ai_analyzer, "build_prompt", _step("build", "PROMPT"))
    monkeypatch.setattr(ai_analyzer, "_generate_json", _step("generate", generate_returns))
    return calls


def test_ok_result_carries_score_and_provenance(monkeypatch):
    calls = _setup(monkeypatch)
    r = ai_analyzer.analyze_market_sentiment()
    assert calls == ["collect", "fetch", "build", "generate"]
    assert r["status"] == "OK" and r["score"] == 30 and r["reason"] == "테스트 사유"
    assert r["error_kind"] is None
    assert r["snapshot"] == SNAP and r["news_count"] == 3
    assert r["model"] == ai_analyzer._GEMINI_MODEL
    assert r["temperature"] == ai_analyzer._TEMPERATURE
    assert r["prompt_version"] == ai_analyzer.PROMPT_VERSION


def test_missing_api_key_is_not_configured_and_calls_nothing(monkeypatch):
    calls = _setup(monkeypatch, client=False)
    r = ai_analyzer.analyze_market_sentiment()
    assert r["status"] == "NOT_CONFIGURED"
    assert r["score"] is None, "키가 없을 때 0점(필터 통과)을 돌려줬다"
    assert calls == [], "키가 없는데 시세·뉴스·프롬프트·Gemini 를 호출했다"


@pytest.mark.parametrize("stage", ["collect", "fetch", "build", "generate"])
@pytest.mark.parametrize("exc", [RuntimeError("boom"), ConnectionError("down"), TimeoutError("slow")],
                         ids=lambda e: type(e).__name__)
def test_failure_in_any_stage_is_failed_with_no_score_and_no_exception(monkeypatch, stage, exc):
    calls = _setup(monkeypatch, raise_in={stage: exc})
    r = ai_analyzer.analyze_market_sentiment()      # 예외가 밖으로 새면 이 줄에서 시험이 실패한다
    assert r["status"] == "FAILED"
    assert r["score"] is None, f"{stage} 단계 실패를 점수 {r['score']!r} 로 돌려줬다"
    assert r["error_kind"] == type(exc).__name__
    assert calls[-1] == stage, "실패한 단계 뒤의 단계를 계속 불렀다"


_BAD_PAYLOADS = [
    "not json", "", "[]", '"text"', "{}", '{"reason": "x"}', '{"score": null, "reason": "x"}',
    '{"score": "30", "reason": "x"}', '{"score": 30.5, "reason": "x"}', '{"score": true, "reason": "x"}',
    '{"score": 30}', '{"score": 30, "reason": 5}',
]


@pytest.mark.parametrize("payload", _BAD_PAYLOADS)
def test_malformed_gemini_answer_is_failed_not_zero(monkeypatch, payload):
    _setup(monkeypatch, generate_returns=payload)
    r = ai_analyzer.analyze_market_sentiment()
    assert r["status"] == "FAILED", f"형식이 틀린 응답 {payload!r} 을 받아들였다"
    assert r["score"] is None


@pytest.mark.parametrize("given,expected", [(150, 100), (-150, -100), (100, 100), (-50, -50), (0, 0)])
def test_score_is_clamped_to_range_and_a_real_zero_stays_ok(monkeypatch, given, expected):
    _setup(monkeypatch, generate_returns=json.dumps({"score": given, "reason": "r"}))
    r = ai_analyzer.analyze_market_sentiment()
    assert r["status"] == "OK" and r["score"] == expected


def test_code_fenced_json_is_accepted(monkeypatch):
    _setup(monkeypatch, generate_returns='```json\n{"score": 5, "reason": "r"}\n```')
    r = ai_analyzer.analyze_market_sentiment()
    assert (r["status"], r["score"], r["reason"]) == ("OK", 5, "r")


def test_failure_does_not_leak_the_exception_message(monkeypatch, caplog):
    _setup(monkeypatch, raise_in={"generate": RuntimeError("SECRET-TOKEN-123")})
    with caplog.at_level(logging.DEBUG, logger="bot"):
        r = ai_analyzer.analyze_market_sentiment()
    assert "SECRET-TOKEN-123" not in caplog.text, "예외 본문이 로그에 남았다"
    assert "SECRET-TOKEN-123" not in json.dumps(r, ensure_ascii=False, default=str), "예외 본문이 결과에 남았다"
    assert r["error_kind"] == "RuntimeError"


def test_generate_json_sends_the_recorded_temperature(monkeypatch):
    seen = {}

    class _Models:
        def generate_content(self, **kwargs):
            seen.update(kwargs)
            return SimpleNamespace(text=' {"score": 1, "reason": "r"} ')

    monkeypatch.setattr(ai_analyzer, "_client", SimpleNamespace(models=_Models()))
    assert ai_analyzer._generate_json("p") == '{"score": 1, "reason": "r"}'
    assert seen["config"].temperature == ai_analyzer._TEMPERATURE, "기록되는 temperature 와 실제로 보낸 값이 다르다"
    assert seen["model"] == ai_analyzer._GEMINI_MODEL


def test_analyzer_source_never_returns_a_literal_zero_score():
    src = (ROOT / "ai_analyzer.py").read_text(encoding="utf-8")
    assert '"score": 0' not in src, "분석기가 실패를 0점으로 돌려주는 코드가 남아 있다"


# ── DB: ai_scores ─────────────────────────────────────────

def _ok(**over):
    r = {"status": "OK", "score": 30, "reason": "사유", "error_kind": None, "model": "m",
         "temperature": 0.2, "prompt_version": "v1", "snapshot": dict(SNAP), "news_count": 3}
    r.update(over)
    return r


def _rows(c):
    return [dict(r) for r in c.execute("SELECT * FROM ai_scores ORDER BY id")]


def test_new_db_has_ai_scores_table(conn):
    assert db.SCHEMA_VERSION == db._MIGRATIONS[-1][0] >= 5
    names = {r["name"] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert "ai_scores" in names
    assert db.schema_version(conn) == db.SCHEMA_VERSION


def test_v4_db_upgrades_and_keeps_data(tmp_path):
    path = tmp_path / "bot.db"
    c = db.open_db(path)
    db.upsert_position(c, SYMBOL, MARKET, qty=3.0, avg_price=100.0, status="OPEN")
    c.execute("DROP TABLE ai_scores")
    c.execute("DELETE FROM schema_version")
    c.execute("INSERT INTO schema_version (version) VALUES (4)")
    c.commit()
    c.close()
    c = db.open_db(path)
    try:
        names = {r["name"] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        assert "ai_scores" in names
        assert c.execute("SELECT version FROM schema_version").fetchone()["version"] == db.SCHEMA_VERSION
        assert db.get_position(c, SYMBOL, MARKET)["qty"] == 3.0
    finally:
        c.close()


@pytest.mark.parametrize("flag", [False, True])
def test_record_ok_roundtrip(conn, flag):
    rid = db.record_ai_score(conn, _ok(), filter_enabled=flag, at="2026-11-30T10:00:00+09:00")
    (row,) = _rows(conn)
    assert row["id"] == rid and row["ts"] == "2026-11-30T10:00:00+09:00"
    assert (row["status"], row["score"], row["reason"], row["error_kind"]) == ("OK", 30, "사유", None)
    assert row["filter_enabled"] == (1 if flag else 0)
    assert (row["model"], row["temperature"], row["prompt_version"], row["news_count"]) == ("m", 0.2, "v1", 3)
    assert json.loads(row["snapshot_json"]) == SNAP


def test_record_failed_keeps_the_attempt_without_a_score(conn):
    db.record_ai_score(conn, _ok(status="FAILED", score=None, error_kind="TimeoutError", snapshot=None),
                       filter_enabled=False)
    (row,) = _rows(conn)
    assert row["status"] == "FAILED" and row["score"] is None and row["error_kind"] == "TimeoutError"
    assert row["snapshot_json"] is None


def test_record_not_configured_has_no_score(conn):
    db.record_ai_score(conn, _ok(status="NOT_CONFIGURED", score=None, snapshot=None, news_count=None),
                       filter_enabled=True)
    (row,) = _rows(conn)
    assert row["status"] == "NOT_CONFIGURED" and row["score"] is None and row["news_count"] is None


@pytest.mark.parametrize("status,score", [
    ("OK", None), ("OK", True), ("OK", 1.5), ("OK", "30"),
    ("FAILED", 0), ("NOT_CONFIGURED", 0), (None, 5), ("WEIRD", None), ("ok", 5),
])
def test_record_rejects_inconsistent_results_and_writes_nothing(conn, status, score):
    with pytest.raises(ValueError):
        db.record_ai_score(conn, _ok(status=status, score=score), filter_enabled=False)
    assert _rows(conn) == []


@pytest.mark.parametrize("status,score,flag", [("OK", None, 0), ("FAILED", 0, 0), ("WEIRD", None, 0), ("OK", 5, 2)])
def test_table_constraints_reject_bad_rows_even_when_bypassing_the_helper(conn, status, score, flag):
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO ai_scores (ts, status, score, filter_enabled) VALUES ('t', ?, ?, ?)",
                     (status, score, flag))


def test_each_attempt_is_a_new_row(conn):
    a = db.record_ai_score(conn, _ok(), filter_enabled=False)
    b = db.record_ai_score(conn, _ok(score=-5), filter_enabled=False)
    assert b > a
    assert [r["score"] for r in _rows(conn)] == [30, -5]


def test_long_reason_is_truncated(conn):
    db.record_ai_score(conn, _ok(reason="가" * 5000), filter_enabled=False)
    (row,) = _rows(conn)
    assert 0 < len(row["reason"]) <= 500


def test_ai_scores_is_not_a_trading_history_table():
    assert "ai_scores" not in db._HISTORY_TABLES, "분석 로그가 '이력 있음' 판정에 들어가면 실전 시작이 거부될 수 있다"


# ── main: 기록은 사이클을 막지 않는다 ─────────────────────

@pytest.mark.parametrize("flag", [False, True])
def test_record_attempt_stores_the_result_and_the_current_filter_setting(conn, monkeypatch, flag):
    monkeypatch.setattr(config, "AI_FILTER_ENABLED", flag)
    main._record_ai_attempt(conn, _ok(), None)
    (row,) = _rows(conn)
    assert row["status"] == "OK" and row["score"] == 30
    assert row["filter_enabled"] == (1 if flag else 0)


def test_record_attempt_with_error_kind_stores_failed_and_ignores_the_result(conn, monkeypatch):
    monkeypatch.setattr(config, "AI_FILTER_ENABLED", False)
    main._record_ai_attempt(conn, _ok(score=99), "KeyError")
    (row,) = _rows(conn)
    assert (row["status"], row["score"], row["error_kind"]) == ("FAILED", None, "KeyError")


def test_record_attempt_with_no_result_stores_failed(conn, monkeypatch):
    monkeypatch.setattr(config, "AI_FILTER_ENABLED", False)
    main._record_ai_attempt(conn, None, "RuntimeError")
    (row,) = _rows(conn)
    assert (row["status"], row["score"], row["error_kind"]) == ("FAILED", None, "RuntimeError")


def test_record_attempt_swallows_a_broken_connection(caplog):
    with caplog.at_level(logging.WARNING):
        main._record_ai_attempt(object(), _ok(), None)      # 예외가 새면 이 줄에서 시험이 실패한다
    assert "AI 점수 기록 실패" in caplog.text


def test_record_attempt_swallows_a_malformed_result_and_writes_nothing(conn, caplog):
    with caplog.at_level(logging.WARNING):
        main._record_ai_attempt(conn, {"score": 5}, None)   # status 가 없는 결과
    assert "AI 점수 기록 실패" in caplog.text
    assert _rows(conn) == []


def _job_calls():
    tree = ast.parse((ROOT / "main.py").read_text(encoding="utf-8"))
    job = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "job")
    names = {"analyze_market_sentiment", "_record_ai_attempt", "run_trading_cycle"}
    found = [(n.lineno, n.col_offset, n.func.id, n) for n in ast.walk(job)
             if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in names]
    found.sort(key=lambda t: (t[0], t[1]))
    return job, found


def test_job_records_the_attempt_after_the_analysis_and_before_the_trading_cycle():
    _, found = _job_calls()
    assert [f[2] for f in found] == ["analyze_market_sentiment", "_record_ai_attempt", "run_trading_cycle"]
    record_call = found[1][3]
    assert [a.id for a in record_call.args if isinstance(a, ast.Name)] == ["conn", "sentiment", "ai_error"]


def test_job_remembers_the_error_kind_when_the_analysis_step_raises():
    job, _ = _job_calls()
    assigned = False
    for handler in (n for n in ast.walk(job) if isinstance(n, ast.ExceptHandler)):
        for node in ast.walk(handler):
            if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "ai_error"
                                                    for t in node.targets):
                assigned = True
    assert assigned, "분석 단계 예외를 ai_error 로 기억하는 코드가 없다"


def test_quick_test_no_longer_says_failures_become_zero():
    src = (ROOT / "main.py").read_text(encoding="utf-8")
    assert "기본값 0으로 처리" not in src
