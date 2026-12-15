"""
T09f — 체결 정산을 브로커 대조(reconcile)보다 먼저 한다.

사건(2026-12-14): 09:45 에 낸 국내 매수 3주가 체결됐는데, 1시간 뒤(10:45) 대조가 그 주문을 "30분을 넘긴 미확정 주문"으로
분류해 유예하지 않았다. 열린 주문의 정산은 대조 뒤, 중단 게이트 뒤의 사이클 안에 있어서 체결 기록 없이 "브로커 3주 / DB 0주"가
설명되지 않는 불일치가 됐고 STATE 중단이 걸렸다. 중단 중에는 정산이 돌지 않아 스스로 풀리지도 않았다.

이 파일이 고정하는 것
  1. 정산을 먼저 하면 같은 상태가 일치로 끝난다(사건 재현 + 정산이 없을 때의 대조군).
  2. 체결 조회는 주문 생성일(KST)로 한다 — 어제 낸 주문을 오늘 조회할 수 있어야 한다.
  3. 실패는 안전한 쪽으로 처리한다(상태를 바꾸지 않고 대조로 넘어간다, DB 불가만 위로 올린다).
  4. 취소를 시도하지 않고, 해외 주문은 건드리지 않는다.
  5. main.job() 에서 정산이 대조보다 앞이고 같은 try 안이며, 주문 구간·중단 상태와 무관하게 돈다.
"""
import ast
import logging
import types
from datetime import datetime, timedelta
from pathlib import Path

import pytest

import db
import kis_domestic as kd
import main
import market_calendar
import reconcile
import risk
import trader

ROOT = Path(__file__).resolve().parent.parent
TICKER = "379800"
ORDER_NO = "0000014489"


@pytest.fixture
def conn(tmp_path):
    c = db.open_db(tmp_path / "bot.db")
    yield c
    c.close()


def _ago(minutes):
    return (db.now_kst() - timedelta(minutes=minutes)).isoformat(timespec="seconds")


def _open_order(conn, *, market="domestic", ticker=TICKER, qty=3, price=21100.0,
                order_no=ORDER_NO, created_at=None):
    """주문번호까지 확정된 열린 매수 주문 하나. created_at 을 주지 않으면 60분 전이다."""
    order_id, _ref = trader._record_order_pending(
        conn, market=market, ticker=ticker, side="BUY", qty=qty, price=price,
        order_type="LIMIT", raw_request={"PDNO": ticker},
    )
    db.update_order_status(conn, order_id, status="SUBMITTED", broker_order_no=order_no,
                           raw_response={"rt_cd": "0"})
    with db.transaction(conn):
        conn.execute("UPDATE orders SET created_at = ? WHERE id = ?",
                     (_ago(60) if created_at is None else created_at, order_id))
    return order_id


def _status(status="FILLED", filled=3.0, avg=21100.0):
    return db.OrderStatus(status=status, filled_qty=filled, avg_fill_price=avg, raw={})


class _Inquiry:
    """체결 조회 대역. 호출 인자를 기록하고, fail_for 에 든 주문번호는 조회 실패로 만든다."""

    def __init__(self, result=None, *, fail_for=()):
        self.calls = []
        self.result = _status() if result is None else result
        self.fail_for = set(fail_for)

    def __call__(self, order_no, *, ticker=None, order_date=None, org_no=None):
        self.calls.append({"order_no": order_no, "ticker": ticker,
                           "order_date": order_date, "org_no": org_no})
        if order_no in self.fail_for:
            raise LookupError("주문을 찾지 못함 (시험)")
        return self.result


def _holding(qty, symbol=TICKER, market="domestic", avg_price=21100.0):
    return {"symbol": symbol, "market": market, "qty": qty, "avg_price": avg_price}


# ── 1. 사건 재현 ──────────────────────────────────────────

def test_filled_order_past_the_timeout_is_settled_and_reconcile_stays_consistent(conn):
    _open_order(conn)                                    # 60분 전에 낸 주문 — 대조의 유예 한도(30분)를 넘겼다
    confirmed = trader.settle_open_orders_before_reconcile(conn, status_fn=_Inquiry())

    assert confirmed == 1
    assert db.list_open_orders(conn) == []
    position = db.get_position(conn, TICKER, "domestic")
    assert position["status"] == "OPEN"
    assert position["qty"] == 3 and position["avg_price"] == 21100.0

    result = reconcile.reconcile(conn, holdings=[_holding(3)], autofix=False)
    assert result["is_consistent"] is True
    assert result["halted"] is False
    assert not reconcile.is_trading_halted(conn)


def test_without_the_settlement_the_same_state_halts(conn):
    """대조군: 정산 없이 대조하면 같은 상태가 STATE 중단이 된다(위 시험이 헛통과하지 않는다는 근거)."""
    _open_order(conn)
    result = reconcile.reconcile(conn, holdings=[_holding(3)], autofix=False)

    assert result["halted"] is True
    assert result["stale_orders"]
    assert reconcile.halt_kind(conn) == "STATE"


# ── 2. 조회일은 주문 생성일(KST) ──────────────────────────

def test_status_is_queried_with_the_order_creation_date(conn):
    _open_order(conn, created_at="2026-12-14T09:45:51+09:00")
    inquiry = _Inquiry()
    trader.settle_open_orders_before_reconcile(conn, status_fn=inquiry)

    assert inquiry.calls == [{"order_no": ORDER_NO, "ticker": TICKER,
                              "order_date": "20261214", "org_no": None}]


def test_the_creation_date_is_converted_to_kst(conn):
    _open_order(conn, created_at="2026-12-13T16:30:00+00:00")     # = 2026-12-14 01:30 KST
    inquiry = _Inquiry()
    trader.settle_open_orders_before_reconcile(conn, status_fn=inquiry)

    assert inquiry.calls[0]["order_date"] == "20261214"


@pytest.mark.parametrize("created_at", ["not-a-time", "2026-12-14T09:45:51", ""],
                         ids=["unparsable", "naive", "empty"])
def test_an_unreadable_creation_time_does_not_invent_a_date(conn, created_at):
    _open_order(conn, created_at=created_at)
    inquiry = _Inquiry()
    trader.settle_open_orders_before_reconcile(conn, status_fn=inquiry)

    assert inquiry.calls[0]["order_date"] is None        # 조회 함수의 기본값(오늘)에 맡긴다


# ── 3. 범위: 국내 주문만, 취소는 하지 않는다 ──────────────

def test_overseas_orders_are_left_alone(conn):
    order_id = _open_order(conn, market="overseas", ticker="QQQ", order_no="B123")
    inquiry = _Inquiry()

    assert trader.settle_open_orders_before_reconcile(conn, status_fn=inquiry) == 0
    assert inquiry.calls == []
    assert db.get_order(conn, order_id)["status"] == "SUBMITTED"


def test_a_stale_unfilled_order_is_not_canceled_here_but_is_marked_unknown(conn, monkeypatch):
    order_id = _open_order(conn, created_at=_ago(90))
    cancels = []
    monkeypatch.setattr(kd, "cancel_order", lambda *a, **kw: cancels.append((a, kw)))

    confirmed = trader.settle_open_orders_before_reconcile(
        conn, status_fn=_Inquiry(_status("SUBMITTED", 0.0, None)))

    assert confirmed == 1
    assert cancels == [], "정산 단계에서 취소를 시도했다"
    assert db.get_order(conn, order_id)["status"] == "UNKNOWN"


# ── 4. 실패는 안전한 쪽으로 ───────────────────────────────

def test_an_inquiry_failure_leaves_the_order_untouched_and_does_not_raise(conn):
    order_id = _open_order(conn)
    inquiry = _Inquiry(fail_for={ORDER_NO})

    assert trader.settle_open_orders_before_reconcile(conn, status_fn=inquiry) == 0
    assert db.get_order(conn, order_id)["status"] == "SUBMITTED"
    assert db.get_position(conn, TICKER, "domestic") is None


def test_an_unexpected_error_on_one_order_is_logged_by_type_and_the_next_is_still_settled(
        conn, monkeypatch, caplog):
    first = _open_order(conn, order_no="0000000001", created_at=_ago(90))
    second = _open_order(conn, order_no="0000000002", created_at=_ago(60))
    real = trader._settle_order

    def flaky(c, order, status_fn, cancel_fn=None):
        if order["id"] == first:
            raise RuntimeError("시험용 오류")
        return real(c, order, status_fn, cancel_fn)

    monkeypatch.setattr(trader, "_settle_order", flaky)
    with caplog.at_level(logging.ERROR, logger="bot"):
        confirmed = trader.settle_open_orders_before_reconcile(conn, status_fn=_Inquiry())

    assert confirmed == 1
    assert db.get_order(conn, first)["status"] == "SUBMITTED"
    assert db.get_order(conn, second)["status"] == "FILLED"
    assert "RuntimeError" in caplog.text


def test_a_failure_while_listing_the_orders_is_contained(conn, monkeypatch, caplog):
    def boom(*a, **kw):
        raise RuntimeError("시험용 오류")

    monkeypatch.setattr(db, "list_open_orders", boom)
    with caplog.at_level(logging.ERROR, logger="bot"):
        assert trader.settle_open_orders_before_reconcile(conn, status_fn=_Inquiry()) == 0
    assert "RuntimeError" in caplog.text


def test_database_unavailable_while_listing_propagates(conn, monkeypatch):
    def boom(*a, **kw):
        raise db.DatabaseUnavailable("시험용")

    monkeypatch.setattr(db, "list_open_orders", boom)
    with pytest.raises(db.DatabaseUnavailable):
        trader.settle_open_orders_before_reconcile(conn, status_fn=_Inquiry())


def test_database_unavailable_while_settling_propagates(conn, monkeypatch):
    _open_order(conn)

    def boom(*a, **kw):
        raise db.DatabaseUnavailable("시험용")

    monkeypatch.setattr(trader, "_settle_order", boom)
    with pytest.raises(db.DatabaseUnavailable):
        trader.settle_open_orders_before_reconcile(conn, status_fn=_Inquiry())


# ── 5. main.job() 연결 ────────────────────────────────────

def _is_settle(call):
    return isinstance(call.func, ast.Name) and call.func.id == "settle_open_orders_before_reconcile"


def _is_reconcile(call):
    f = call.func
    return (isinstance(f, ast.Attribute) and f.attr == "reconcile"
            and isinstance(f.value, ast.Name) and f.value.id == "reconcile")


def _call_lines(nodes, pred):
    return sorted(c.lineno for n in nodes for c in ast.walk(n)
                  if isinstance(c, ast.Call) and pred(c))


def test_job_settles_before_it_reconciles_inside_the_same_guarded_block():
    tree = ast.parse((ROOT / "main.py").read_text(encoding="utf-8"))
    job = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "job")

    assert len(_call_lines([job], _is_settle)) == 1, "job() 에서 정산 호출이 한 번이 아니다"
    assert len(_call_lines([job], _is_reconcile)) == 1, "job() 에서 대조 호출이 한 번이 아니다"
    guarded = [t for t in ast.walk(job) if isinstance(t, ast.Try)
               and _call_lines(t.body, _is_settle) and _call_lines(t.body, _is_reconcile)]
    assert len(guarded) == 1, "정산과 대조가 같은 try 블록 안에 있지 않다"
    assert _call_lines(guarded[0].body, _is_settle)[0] < _call_lines(guarded[0].body, _is_reconcile)[0]


def _win(orderable):
    return {"orderable": orderable, "label": "시험", "reason": "시험",
            "local_time": datetime(2026, 12, 14, 21, 0, tzinfo=db.KST)}


@pytest.fixture
def job_calls(conn, monkeypatch):
    """job() 의 바깥 의존성만 대체하고 호출 순서를 기록한다. 양쪽 시장이 모두 닫혀 있다(주문 구간 밖)."""
    calls = []
    monkeypatch.setattr(main, "get_bot_state", lambda: types.SimpleNamespace(conn=conn))
    monkeypatch.setattr(main, "_ERROR_STREAK", risk.ErrorStreak())
    monkeypatch.setattr(main.reconcile, "reconcile", lambda c, **kw: calls.append("reconcile"))
    monkeypatch.setattr(main, "settle_open_orders_before_reconcile",
                        lambda c, **kw: calls.append("settle"))
    monkeypatch.setattr(main, "run_trading_cycle", lambda *a, **kw: calls.append("cycle"))
    monkeypatch.setattr(main, "analyze_market_sentiment", lambda: {"score": 1, "reason": "시험"})
    monkeypatch.setattr(main, "market_windows", lambda now=None: {
        market_calendar.MARKET_US: _win(False), market_calendar.MARKET_KRX: _win(False)})
    return calls


def test_job_settles_then_reconciles_outside_the_order_window_and_under_a_halt(conn, job_calls):
    reconcile.halt_trading(conn, "시험용 중단")            # 전면 중단 상태
    main.job()

    assert job_calls == ["settle", "reconcile"]


def test_job_skips_the_cycle_when_the_database_is_unavailable_during_settlement(
        job_calls, monkeypatch):
    def boom(c, **kw):
        job_calls.append("settle")
        raise db.DatabaseUnavailable("시험용")

    monkeypatch.setattr(main, "settle_open_orders_before_reconcile", boom)
    main.job()                                           # 예외가 밖으로 나가지 않는다

    assert job_calls == ["settle"]
