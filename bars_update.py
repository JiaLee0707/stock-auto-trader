"""
국내 일봉 갱신 명령 (T11a) — `python -m bars_update [--write]`

KIS 국내주식기간별시세(일/주/월/년)(`docs/kis_api_fields.md` §4, API `v1_국내주식-016`)로 최근 일봉을 받아
`data/bars/{종목}.csv` 에 **이어 붙인다**. 기본은 읽기 전용 미리보기이고, `--write` 를 줄 때만 저장한다.

안전 설계 — 일봉은 매수 판단의 입력이라, 틀린 봉이 들어가는 것이 가장 위험하다:
  - **원주가**(`FID_ORG_ADJ_PRC=1`)로 요청한다. 기존 CSV 는 KRX 종가(분배락이 반영되지 않은 원주가)다.
    수정주가(0)로 받으면 같은 날짜의 값이 달라져 시리즈가 섞인다.
  - 겹치는 날짜의 종가가 CSV 와 **하나라도 다르면 아무것도 쓰지 않는다**(원주가·종목이 맞는지의 실제 검증이다).
    겹치는 날짜가 너무 적어 검증할 수 없을 때도 쓰지 않는다.
  - 새 봉은 CSV 의 마지막 날짜 뒤에만 붙고, 사이에 빠진 거래일이 있거나 거래일이 아닌 날의 봉이 있으면 쓰지 않는다.
  - 오늘(KST)의 봉은 받지 않는다(확정 봉만 — `history.get_confirmed_bars` 와 같은 규칙).
  - 조회만 한다(`request_read`). 주문 함수·DB 는 건드리지 않는다. 모의 모드에서만 실행한다.
  - 응답 본문·URL 을 출력하지 않는다. 오류는 타입(또는 문서에 있는 응답 코드)만 남긴다.
문서에 없는 해석은 하지 않는다: `prdy_vrss`·`prdy_vrss_sign` 의 값 의미, `prtt_rate` 의 단위, `rt_cd` 의 성공 값은
이 API 의 문서에 없다. 앞의 둘은 쓰지 않고, 락 구분 코드와 분할 비율은 **받은 문자열 그대로** 메타에 남긴다.
`rt_cd` 는 있으면 "0" 이어야 통과시킨다(주문 API 에서 쓰는 값이며 이 API 문서로 확인된 것은 아니다 — 틀리면 시끄럽게 실패하는 쪽이다).
"""
import argparse
import re
import shutil
import sys
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import config
import history
import market_calendar
from errfmt import exc_summary
from kis_overseas import request_read

KST = ZoneInfo("Asia/Seoul")

TR_ID = "FHKST03010100"          # 실전·모의 동일 (docs/kis_api_fields.md §4)
PATH = "/uapi/domestic-stock/v1/quotations/inquire-daily-itemchartprice"
ORG_ADJ_RAW = "1"                # 0:수정주가, 1:원주가
DEFAULT_DAYS = 140               # 요청 구간(달력일). 1회 최대 100건 안에 들어오는 길이이며 분배락이 1회 이상 겹친다.
MAX_ROWS = 100
MIN_OVERLAP = 20                 # 겹치는 날짜가 이보다 적으면 기존 일봉과 맞는지 검증할 수 없다
REQUIRED_KEYS = ("stck_bsop_date", "stck_oprc", "stck_hgpr", "stck_lwpr", "stck_clpr", "acml_vol")
NO_LOCK = "00"
SOURCE_NAME = "kis-inquire-daily-itemchartprice"

_DATE_RE = re.compile(r"\d{8}")
_INT_RE = re.compile(r"\d+")


class FetchError(RuntimeError):
    """조회 실패. 메시지에는 응답 본문·URL 을 넣지 않는다."""


class RowError(ValueError):
    """응답 행이 문서의 형식과 다르다."""


# ── 응답 행 → 봉 (순수) ────────────────────────────────────

def _to_int(value, label: str) -> int:
    if not isinstance(value, str) or not _INT_RE.fullmatch(value.strip()):
        raise RowError(f"{label}: 정수 문자열이 아닙니다")
    return int(value.strip())


def rows_to_bars(rows) -> list[dict]:
    """`output2` 행 목록을 봉 목록(날짜 오름차순)으로 바꾼다. 형식이 하나라도 틀리면 RowError."""
    if not isinstance(rows, list):
        raise RowError("output2 가 배열이 아닙니다")
    bars, seen = [], set()
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            raise RowError(f"{i}번째 행이 객체가 아닙니다")
        for key in REQUIRED_KEYS:
            if key not in row:
                raise RowError(f"{i}번째 행에 {key} 가 없습니다")
        raw_date = row["stck_bsop_date"]
        if not isinstance(raw_date, str) or not _DATE_RE.fullmatch(raw_date):
            raise RowError(f"{i}번째 행의 날짜가 YYYYMMDD 형식이 아닙니다")
        try:
            day = date(int(raw_date[:4]), int(raw_date[4:6]), int(raw_date[6:]))
        except ValueError:
            raise RowError(f"{i}번째 행의 날짜가 달력에 없는 날입니다") from None
        o = _to_int(row["stck_oprc"], f"{i}번째 행 시가")
        h = _to_int(row["stck_hgpr"], f"{i}번째 행 고가")
        low = _to_int(row["stck_lwpr"], f"{i}번째 행 저가")
        c = _to_int(row["stck_clpr"], f"{i}번째 행 종가")
        v = _to_int(row["acml_vol"], f"{i}번째 행 거래량")
        if min(o, h, low, c) <= 0:
            raise RowError(f"{i}번째 행의 가격이 0 이하입니다")
        if low > min(o, c) or h < max(o, c):
            raise RowError(f"{i}번째 행이 저가 ≤ 시가·종가 ≤ 고가를 어깁니다")
        if day in seen:
            raise RowError(f"{i}번째 행의 날짜가 중복입니다")
        seen.add(day)
        lock = row.get("flng_cls_code")
        lock = lock.strip() if isinstance(lock, str) and lock.strip() else NO_LOCK
        rate = row.get("prtt_rate")
        rate = rate.strip() if isinstance(rate, str) else None
        bars.append({"date": day, "open": o, "high": h, "low": low, "close": c, "volume": v,
                     "lock": lock, "prtt_rate": rate})
    return sorted(bars, key=lambda b: b["date"])


# ── 갱신 계획 (순수) ───────────────────────────────────────

@dataclass
class Plan:
    new_bars: list = field(default_factory=list)
    overlap: int = 0
    close_mismatches: list = field(default_factory=list)   # (날짜, 기존 종가, 받은 종가)
    other_diffs: int = 0                                    # 종가 외(시가·고가·저가·거래량)가 다른 겹침 행 수 — 참고용
    locks: list = field(default_factory=list)               # 락 구분 코드가 00 이 아닌 봉(받은 문자열 그대로)
    excluded_today: int = 0
    errors: list = field(default_factory=list)
    warnings: list = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors


def _last_session_before(day: date, is_session_day) -> date | None:
    for k in range(1, 11):
        d = day - timedelta(days=k)
        if is_session_day(market_calendar.MARKET_KRX, d):
            return d
    return None


def plan_update(existing: list[dict], fetched: list[dict], *, today: date, is_session_day=None,
                min_overlap: int = MIN_OVERLAP) -> Plan:
    """
    기존 일봉(`history.load_bars` 결과, 날짜 오름차순)과 받은 봉(`rows_to_bars` 결과)으로 갱신 계획을 세운다.
    **하나라도 어긋나면 `errors` 에 적는다 — 호출부는 errors 가 있으면 아무것도 쓰지 않는다.**
    """
    if is_session_day is None:
        is_session_day = market_calendar.is_session_day
    plan = Plan()
    if not existing:
        plan.errors.append("기존 일봉이 없습니다")
        return plan
    by_date = {b["date"]: b for b in existing}
    first_iso, last_iso = existing[0]["date"], existing[-1]["date"]

    usable = [b for b in fetched if b["date"] < today]
    plan.excluded_today = len(fetched) - len(usable)

    for b in usable:
        iso = b["date"].isoformat()
        if b["lock"] != NO_LOCK:
            plan.locks.append({"date": iso, "flng_cls_code": b["lock"], "prtt_rate": b["prtt_rate"]})
        if iso in by_date:
            plan.overlap += 1
            e = by_date[iso]
            if float(b["close"]) != e["close"]:
                plan.close_mismatches.append((iso, e["close"], b["close"]))
            elif (float(b["open"]), float(b["high"]), float(b["low"]), float(b["volume"])) != (
                    e["open"], e["high"], e["low"], e["volume"]):
                plan.other_diffs += 1
        elif iso > last_iso:
            plan.new_bars.append(b)
        elif iso < first_iso:
            continue    # 기존 일봉보다 앞선 날짜는 쓰지 않는다
        else:
            plan.errors.append(f"{iso}: 기존 일봉의 범위 안인데 기존 일봉에 없는 날짜입니다")

    if plan.close_mismatches:
        d, e_close, f_close = plan.close_mismatches[0]
        plan.errors.append(
            f"겹치는 날짜 {plan.overlap}개 중 종가가 다른 날짜가 {len(plan.close_mismatches)}개입니다 "
            f"(예: {d} 기존 {e_close:,.0f} / 받은 {f_close:,}) — 원주가·종목이 맞지 않을 수 있어 저장하지 않습니다")
    if plan.overlap < min_overlap:
        plan.errors.append(f"겹치는 날짜가 {plan.overlap}개로 최소 {min_overlap}개보다 적습니다 — 기존 일봉과 맞는지 검증할 수 없습니다")

    plan.new_bars.sort(key=lambda b: b["date"])
    for b in plan.new_bars:
        if not is_session_day(market_calendar.MARKET_KRX, b["date"]):
            plan.errors.append(f"{b['date'].isoformat()}: 달력상 거래일이 아닌 날짜에 봉이 있습니다")
    if plan.new_bars:
        have = {b["date"] for b in plan.new_bars}
        d = date.fromisoformat(last_iso) + timedelta(days=1)
        while d <= plan.new_bars[-1]["date"]:
            if is_session_day(market_calendar.MARKET_KRX, d) and d not in have:
                plan.errors.append(f"{d.isoformat()}: 빠진 거래일이 있습니다(받은 봉에 없음)")
            d += timedelta(days=1)

    expected = _last_session_before(today, is_session_day)
    latest = plan.new_bars[-1]["date"] if plan.new_bars else date.fromisoformat(last_iso)
    if expected is not None and latest < expected:
        plan.warnings.append(f"직전 거래일({expected.isoformat()})의 봉이 아직 없습니다(마지막 {latest.isoformat()})")
    return plan


def build_meta(existing_meta: dict, plan: Plan, *, now: datetime) -> dict:
    """저장할 메타. 겹침 검증을 통과했을 때만 부르므로 원주가(`adjusted=False`)로 기록한다."""
    meta = dict(existing_meta)
    meta["adjusted"] = False
    meta["adjusted_note"] = ("원주가(분배락 미반영). 기존 CSV 와 KIS 일봉(FID_ORG_ADJ_PRC=1)의 겹치는 날짜 종가가 모두 같음을 "
                             "확인하고 이어 붙였다")
    sources = list(meta.get("sources") or ([meta["source"]] if meta.get("source") else []))
    if SOURCE_NAME not in sources:
        sources.append(SOURCE_NAME)
    meta["sources"] = sources
    updates = list(meta.get("kis_updates") or [])
    updates.append({"at": now.isoformat(timespec="seconds"), "added": len(plan.new_bars),
                    "first": plan.new_bars[0]["date"].isoformat(), "last": plan.new_bars[-1]["date"].isoformat()})
    meta["kis_updates"] = updates[-20:]
    locks = {item["date"]: item for item in (meta.get("kis_lock_days") or [])}
    for item in plan.locks:
        locks[item["date"]] = item
    meta["kis_lock_days"] = [locks[k] for k in sorted(locks)]
    return meta


# ── 조회 ───────────────────────────────────────────────────

def fetch_rows(symbol: str, start: date, end: date) -> list:
    """KIS 일봉(원주가)을 조회해 `output2` 행 목록을 돌려준다. 실패는 FetchError(본문·URL 없음)."""
    url = f"{config.KIS_BASE_URL}{PATH}"
    params = {
        "FID_COND_MRKT_DIV_CODE": "J",
        "FID_INPUT_ISCD": symbol,
        "FID_INPUT_DATE_1": start.strftime("%Y%m%d"),
        "FID_INPUT_DATE_2": end.strftime("%Y%m%d"),
        "FID_PERIOD_DIV_CODE": "D",
        "FID_ORG_ADJ_PRC": ORG_ADJ_RAW,
    }
    try:
        resp = request_read("GET", url, TR_ID, params=params)
    except Exception as e:
        raise FetchError(f"요청 실패({exc_summary(e)})") from None
    if resp.status_code != 200:
        raise FetchError(f"HTTP {resp.status_code}")
    try:
        data = resp.json()
    except ValueError:
        raise FetchError("응답이 JSON 이 아닙니다") from None
    if not isinstance(data, dict):
        raise FetchError("응답이 JSON 객체가 아닙니다")
    rt_cd = data.get("rt_cd")
    if rt_cd is not None and str(rt_cd) != "0":
        raise FetchError(f"조회 실패 응답(rt_cd={rt_cd!r}, msg_cd={data.get('msg_cd')!r})")
    rows = data.get("output2")
    if not isinstance(rows, list) or not rows:
        raise FetchError("output2 가 비어 있거나 배열이 아닙니다")
    return rows


# ── 저장 뒤 재확인 ─────────────────────────────────────────

def _verify_written(symbol: str, existing: list[dict], plan: Plan, today: date) -> list[str]:
    problems = []
    after = history.load_bars(symbol)
    n = len(existing)
    if len(after) != n + len(plan.new_bars):
        problems.append(f"저장 뒤 행 수가 {len(after)} 입니다(기대 {n + len(plan.new_bars)})")
    else:
        if [(b["date"], b["close"]) for b in after[:n]] != [(b["date"], b["close"]) for b in existing]:
            problems.append("기존 일봉의 날짜·종가가 바뀌었습니다")
        if [(b["date"], b["close"]) for b in after[n:]] != [
                (b["date"].isoformat(), float(b["close"])) for b in plan.new_bars]:
            problems.append("새 봉의 날짜·종가가 기대와 다릅니다")
    confirmed = history.get_confirmed_bars(symbol, as_of=today)
    if not confirmed or confirmed[-1]["date"] != plan.new_bars[-1]["date"].isoformat():
        problems.append("확정 일봉의 마지막 날짜가 새 봉의 마지막 날짜와 다릅니다")
    if history.load_meta(symbol).get("adjusted") is not False:
        problems.append("메타의 adjusted 가 false 가 아닙니다")
    return problems


# ── CLI ────────────────────────────────────────────────────

def main(argv=None, *, now: datetime | None = None) -> int:
    ap = argparse.ArgumentParser(prog="bars_update", description="국내 일봉을 KIS 에서 받아 CSV 에 이어 붙인다(기본은 미리보기).")
    ap.add_argument("--write", action="store_true", help="검증이 모두 통과하면 저장")
    ap.add_argument("--symbol", default=None, help="종목코드(기본: config.DOMESTIC_TICKER)")
    ap.add_argument("--days", type=int, default=DEFAULT_DAYS, help=f"조회 구간(달력일, 30~200, 기본 {DEFAULT_DAYS})")
    args = ap.parse_args(argv)

    if not config.IS_MOCK:
        print("중단: 이 도구는 모의 모드(IS_MOCK_TRADING=True)에서만 실행합니다. 아무것도 하지 않았습니다.")
        return 1
    if not 30 <= args.days <= 200:
        print("중단: --days 는 30~200 이어야 합니다.")
        return 1
    now = now if now is not None else datetime.now(KST)
    if now.tzinfo is None:
        print("중단: 현재 시각에 tz 가 없습니다.")
        return 1
    today = now.astimezone(KST).date()
    symbol = args.symbol or config.DOMESTIC_TICKER

    existing = history.load_bars(symbol)
    if not existing:
        print(f"중단: {symbol} 의 기존 일봉이 없습니다 — 먼저 KRX CSV 로 초기 적재가 필요합니다(이 도구는 이어 붙이기 전용).")
        return 1

    end = today - timedelta(days=1)
    start = end - timedelta(days=args.days)
    try:
        rows = fetch_rows(symbol, start, end)
        fetched = rows_to_bars(rows)
    except (FetchError, RowError) as e:
        print(f"중단: {e}")
        return 1

    plan = plan_update(existing, fetched, today=today)
    if len(rows) >= MAX_ROWS:
        plan.warnings.append(f"받은 봉이 {len(rows)}개로 1회 상한({MAX_ROWS})에 닿았습니다 — 조회 구간의 앞쪽이 잘렸을 수 있습니다")

    mode = "저장" if args.write else "미리보기"
    print(f"[일봉 갱신 {mode}] 종목 {symbol}, 요청 {start:%Y-%m-%d}~{end:%Y-%m-%d}(원주가), 받은 봉 {len(fetched)}개, "
          f"겹침 {plan.overlap}개(종가 불일치 {len(plan.close_mismatches)}개, 그 밖의 값 차이 {plan.other_diffs}개), "
          f"오늘 이후 제외 {plan.excluded_today}개, 새 봉 {len(plan.new_bars)}개")
    for b in plan.new_bars[:10]:
        print(f"  새 봉 {b['date'].isoformat()} 시 {b['open']:,} 고 {b['high']:,} 저 {b['low']:,} 종 {b['close']:,} 거래량 {b['volume']:,}")
    for item in plan.locks:
        print(f"  락 구분 표시 {item['date']}: flng_cls_code={item['flng_cls_code']} prtt_rate={item['prtt_rate']}")
    for w in plan.warnings:
        print(f"  경고: {w}")
    if not plan.ok:
        for err in plan.errors:
            print(f"  오류: {err}")
        print("검증 실패: 아무것도 쓰지 않았습니다.")
        return 1
    if not plan.new_bars:
        print("추가할 봉이 없습니다(이미 최신). 검증은 통과했습니다.")
        return 0
    if not args.write:
        print("검증 통과. 미리보기였습니다 — 저장하려면 --write 를 붙이세요.")
        return 0

    path = history._bars_path(symbol)
    backup = path.with_name(f"{path.name}.bak-{now.astimezone(KST):%Y%m%d-%H%M%S}")
    shutil.copy2(path, backup)
    meta = build_meta(history.load_meta(symbol), plan, now=now)
    std_rows = [{"date": b["date"].isoformat(), "open": b["open"], "high": b["high"], "low": b["low"],
                 "close": b["close"], "volume": b["volume"]} for b in plan.new_bars]
    history.update_from_rows(symbol, std_rows, meta)
    problems = _verify_written(symbol, existing, plan, today)
    if problems:
        for p in problems:
            print(f"  오류: {p}")
        print(f"저장 뒤 검증 실패: 저장본을 쓰지 말고 백업({backup.name})으로 되돌린 뒤 출력을 붙여 주세요.")
        return 1
    print(f"저장 완료: 새 봉 {len(plan.new_bars)}개 추가(백업 {backup.name}), 저장 뒤 재확인 통과")
    return 0


if __name__ == "__main__":
    sys.exit(main())
