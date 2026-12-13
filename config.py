"""
설정 로드 모듈.
모의/실전 도메인을 IS_MOCK_TRADING 플래그로 자동 전환.
"""
import os
import logging
from dotenv import load_dotenv

load_dotenv()

# ── 옛 설정 이름 경고 (T07) ──────────────────────────────
# 삭제되었거나 이름이 바뀐 설정을 `.env` 에 그대로 두면, 사용자는 그 값이 아직
# 동작한다고 믿는다. 그러면 "왜 주문 수량이 예상과 다른가"를 알 수 없다.
#
# **값은 절대 출력하지 않는다**(절대 규칙 2) — 이름과 "무시됨"만 남긴다.
# 목록에 없는 이름은 검사하지 않는다: 오타를 넓게 잡으려다 멀쩡한 설정을
# 경고하면 경고 자체가 무시된다.
OBSOLETE_ENV_NAMES = {
    "TAKE_PROFIT_STEPS": "T06 에서 삭제(부분 익절 폐기). 대신 TAKE_PROFIT_PCT 를 쓰세요.",
    "TAKE_PROFIT_THRESHOLD": "T06 에서 삭제(미사용 상태였음). 대신 TAKE_PROFIT_PCT 를 쓰세요.",
    "STOP_LOSS_THRESHOLD": "T06 에서 이름 변경. 대신 STOP_LOSS_PCT 를 쓰세요.",
    "BUY_RATIO": "T07 에서 삭제(비중 방식 폐기). 대신 RISK_PER_TRADE_PCT / MAX_POSITION_PCT 를 쓰세요.",
    "DOMESTIC_BUY_RATIO": "T07 에서 삭제(비중 방식 폐기). 해외와 같은 위험 규칙을 씁니다.",
}


def warn_obsolete_env(environ=None) -> list[str]:
    """
    더 이상 읽지 않는 설정 이름이 환경에 남아 있으면 경고한다 (T07).

    반환: 경고한 이름 목록(테스트·보고용). 값은 읽지도 출력하지도 않는다.
    """
    env = os.environ if environ is None else environ
    found = [name for name in OBSOLETE_ENV_NAMES if env.get(name) not in (None, "")]
    for name in sorted(found):
        logging.getLogger("bot").warning(
            f"⚠️ 설정 {name} 은(는) 더 이상 사용되지 않습니다(무시됨) — "
            f"{OBSOLETE_ENV_NAMES[name]}"
        )
    return found


# ── 모드 판정 (T01b: IS_MOCK_TRADING 단일 기준) ──────────
# 모의/실전 판정은 IS_MOCK_TRADING 하나로만 한다.
# 허용값은 true/false(대소문자 무시)뿐이며, 그 외 값은 조용히 실전으로 넘어가지 않고 종료한다.
_LIVE_CONFIRM_VALUE = "YES_I_UNDERSTAND"


def resolve_is_mock(raw: str | None) -> bool | None:
    """
    IS_MOCK_TRADING 문자열을 모의 여부로 해석한다.

    반환: True(모의) / False(실전) / None(허용되지 않는 값).
    "true"/"false" 만 허용하며 대소문자·앞뒤 공백은 무시한다.
    미설정(None)은 모의(True)가 기본값이지만, 여기서는 호출부가 기본값을 채운다.
    """
    if raw is None:
        return None
    value = raw.strip().lower()
    if value == "true":
        return True
    if value == "false":
        return False
    return None


def _load_is_mock() -> bool:
    """환경변수를 읽어 모의 여부를 확정한다. 값이 잘못되면 로그 후 즉시 종료한다."""
    raw = os.getenv("IS_MOCK_TRADING", "True")
    resolved = resolve_is_mock(raw)
    if resolved is None:
        message = (
            f"IS_MOCK_TRADING 값이 올바르지 않습니다: {raw!r}. "
            "true 또는 false 만 허용합니다(대소문자 무시). "
            "잘못된 값으로 실전 주문이 나가지 않도록 종료합니다."
        )
        logging.getLogger("bot").critical(message)
        # 로깅이 아직 설정되지 않았어도 이유가 보이도록 SystemExit 메시지로도 남긴다.
        raise SystemExit(message)
    return resolved


IS_MOCK = _load_is_mock()

# TRADING_MODE 는 모드 판정에 쓰지 않는다. 표시용으로만 IS_MOCK 에서 유도한다.
TRADING_MODE = "paper" if IS_MOCK else "live"


def check_trading_mode_env(derived_mode: str, raw: str | None) -> None:
    """
    TRADING_MODE 가 유도값과 충돌하면 즉시 종료한다.

    모드 판정이 두 곳으로 갈라지면 오설정이 실전 오발주로 이어질 수 있으므로,
    어긋난 값을 무시하지 않고 시작 단계에서 멈춘다.
    """
    if raw is None:
        return
    value = raw.strip().lower()
    if not value or value == derived_mode:
        return
    message = (
        f"TRADING_MODE={value!r} 가 IS_MOCK_TRADING 에서 유도한 모드({derived_mode!r})와 다릅니다. "
        "모드 판정은 IS_MOCK_TRADING 하나로만 하므로, 혼동을 막기 위해 종료합니다. "
        "TRADING_MODE 환경변수를 제거하거나 IS_MOCK_TRADING 과 일치시키세요."
    )
    logging.getLogger("bot").critical(message)
    raise SystemExit(message)


check_trading_mode_env(TRADING_MODE, os.getenv("TRADING_MODE"))

CONFIRM_LIVE = os.getenv("CONFIRM_LIVE", "")


def live_guard_error(is_mock: bool, confirm_live: str) -> str | None:
    """실전 모드인데 확인값이 없으면 오류 메시지를, 아니면 None을 돌려준다."""
    if is_mock:
        return None
    if confirm_live == _LIVE_CONFIRM_VALUE:
        return None
    return (
        f"IS_MOCK_TRADING=False(실전) 인데 CONFIRM_LIVE={_LIVE_CONFIRM_VALUE} 가 없습니다. "
        "실전 주문을 막기 위해 종료합니다."
    )


def enforce_trading_mode() -> None:
    """가드 위반 시 로그를 남기고 SystemExit로 즉시 종료한다."""
    error = live_guard_error(IS_MOCK, CONFIRM_LIVE)
    if error:
        logging.getLogger("bot").critical(error)
        raise SystemExit(1)


def risk_config_error(*, capital_cap_krw, max_drawdown_pct, daily_loss_limit_pct,
                      halt_action, overseas_enabled,
                      max_consecutive_errors=None, unknown_timeout_minutes=None,
                      bars_max_lag_sessions=None,
                      event_filter_enabled=None, no_entry_dates=None,
                      vix_filter_enabled=None, vix_entry_max=None, vix_max_age_days=None) -> str | None:
    """
    손실 한도 설정이 안전하게 쓸 수 있는 값인지 확인한다 (T09b). 문제가 있으면 사유 문자열, 없으면 None.
    순수 함수 — 설정 모듈의 전역값을 읽지 않는다(테스트가 값을 직접 넘긴다).
    """
    if not (capital_cap_krw > 0):
        return ("CAPITAL_CAP_KRW 가 0 이하입니다. 낙폭·일일 손실 한도는 이 값을 기준으로 계산하므로 "
                "양수여야 합니다(예: 200000). 상한 없이 시작하지 않습니다.")
    for name, value in (("MAX_DRAWDOWN_PCT", max_drawdown_pct),
                        ("DAILY_LOSS_LIMIT_PCT", daily_loss_limit_pct)):
        if not (0 < value <= 100):
            return f"{name}={value!r} 가 올바르지 않습니다. 0 초과 100 이하여야 합니다(끌 수 없습니다)."
    if halt_action == "liquidate":
        return ("HALT_ACTION=liquidate 는 구현되지 않았습니다(모의 서버에서 검증된 적 없는 전량 매도 경로). "
                "hold 로 두세요.")
    if halt_action != "hold":
        return f"HALT_ACTION={halt_action!r} 가 올바르지 않습니다. hold 만 쓸 수 있습니다."
    if overseas_enabled:
        return ("IS_OVERSEAS_ENABLED=true 입니다. 해외 손익은 환율을 반영하지 않아 손실 한도를 계산할 수 없고 "
                "해외 체결조회·취소도 미구현이라 false 로 두세요.")
    if max_consecutive_errors is not None and not (
            isinstance(max_consecutive_errors, int) and max_consecutive_errors >= 1):
        return (f"MAX_CONSECUTIVE_ERRORS={max_consecutive_errors!r} 가 올바르지 않습니다. "
                "1 이상의 정수여야 합니다(끌 수 없습니다).")
    if unknown_timeout_minutes is not None and not (
            0 < float(unknown_timeout_minutes) < float("inf")):
        return (f"UNKNOWN_TIMEOUT_MINUTES={unknown_timeout_minutes!r} 가 올바르지 않습니다. "
                "0 보다 큰 유한한 숫자여야 합니다(분).")
    if bars_max_lag_sessions is not None and not (
            isinstance(bars_max_lag_sessions, int) and not isinstance(bars_max_lag_sessions, bool)
            and 0 <= bars_max_lag_sessions <= 5):
        return (f"BARS_MAX_LAG_SESSIONS={bars_max_lag_sessions!r} 가 올바르지 않습니다. "
                "0 이상 5 이하의 정수여야 합니다(거래일 수, 끌 수 없습니다).")
    if event_filter_enabled:
        # 지연 import: 설정 모듈이 import 시점에 판정 모듈(entry_filters → models)에 의존하지 않게 한다.
        from entry_filters import parse_date_list
        dates, invalid = parse_date_list(no_entry_dates)
        if invalid:
            shown = ", ".join(repr(item) for item in invalid[:3])
            return (f"NO_ENTRY_DATES 에 해석할 수 없는 항목이 있습니다: {shown}. "
                    "쉼표로 구분한 YYYY-MM-DD 형식(예: 2026-01-02)으로 쓰세요.")
        if not dates:
            return ("EVENT_FILTER_ENABLED=true 인데 NO_ENTRY_DATES 가 비어 있습니다. "
                    "막을 날짜(YYYY-MM-DD, 쉼표 구분)를 적거나 필터를 끄세요.")
    if vix_filter_enabled:
        # 지연 import: 위 이벤트 필터 검사와 같은 이유다.
        from entry_filters import parse_positive_float, parse_positive_int
        if parse_positive_float(vix_entry_max) is None:
            return ("VIX_FILTER_ENABLED=true 인데 VIX_ENTRY_MAX 가 비었거나 올바르지 않습니다. "
                    "0 보다 큰 숫자(예: 12.5)로 적거나 필터를 끄세요.")
        if parse_positive_int(vix_max_age_days) is None:
            return ("VIX_FILTER_ENABLED=true 인데 VIX_MAX_AGE_DAYS 가 비었거나 올바르지 않습니다. "
                    "1 이상의 정수(달력일 수)로 적거나 필터를 끄세요.")
    return None


def enforce_risk_config() -> None:
    """손실 한도 설정이 위험하면 로그를 남기고 SystemExit 로 즉시 종료한다 (T09b). 어떤 API 호출보다 먼저 부른다."""
    error = risk_config_error(
        capital_cap_krw=CAPITAL_CAP_KRW, max_drawdown_pct=MAX_DRAWDOWN_PCT,
        daily_loss_limit_pct=DAILY_LOSS_LIMIT_PCT, halt_action=HALT_ACTION,
        overseas_enabled=IS_OVERSEAS_ENABLED,
        max_consecutive_errors=MAX_CONSECUTIVE_ERRORS,
        unknown_timeout_minutes=UNKNOWN_TIMEOUT_MINUTES,
        bars_max_lag_sessions=BARS_MAX_LAG_SESSIONS,
        event_filter_enabled=EVENT_FILTER_ENABLED,
        no_entry_dates=NO_ENTRY_DATES,
        vix_filter_enabled=VIX_FILTER_ENABLED,
        vix_entry_max=VIX_ENTRY_MAX,
        vix_max_age_days=VIX_MAX_AGE_DAYS,
    )
    if error:
        logging.getLogger("bot").critical(f"🚨 설정 오류 — 시작을 거부합니다: {error}")
        raise SystemExit(1)


BOT_MODES = ("MOCK", "LIVE")


def bot_mode_error(*, recorded, current, has_history) -> str | None:
    """
    상태 DB 를 쓴 모드(MOCK/LIVE)와 지금 모드가 같은지 판정한다 (T09b-4). 문제가 있으면 사유 문자열, 없으면 None. 순수 함수.

    모의 DB 의 포지션·주문·손실 기준선·고점이 실전 첫 사이클로 이어지면 안 되므로 **어느 방향이든** 다르면 거부한다.
    기록이 없는데 이전 기록(주문·포지션 등)이 있는 DB 는 어떤 모드로 쓰였는지 알 수 없다 — 실전으로는 시작하지 않는다.
    (모의로는 시작하고 호출부가 기록한다: 실전을 한 번도 돌리지 않았으므로 기존 DB 는 모의 DB 로 본다.)
    """
    if current not in BOT_MODES:
        return f"현재 모드 {current!r} 를 알 수 없습니다(MOCK 또는 LIVE 여야 합니다)"
    if recorded is None:
        if has_history and current == "LIVE":
            return ("이 DB 에는 이전 기록(주문·포지션·자산 등)이 있는데 어떤 모드로 쓰였는지 기록이 없습니다. "
                    "모의 기록이 실전 첫 사이클로 이어질 수 있으므로 실전으로 시작하지 않습니다. 실전에는 새 DB 경로(DB_PATH)를 쓰세요")
        return None
    if recorded not in BOT_MODES:
        return (f"DB 에 기록된 모드({recorded!r})를 알아볼 수 없습니다. 어떤 모드로 쓰인 DB 인지 모르므로 시작하지 않습니다. "
                "DB 를 확인하거나 새 DB 경로(DB_PATH)를 쓰세요")
    if recorded != current:
        return (f"이 DB 는 {recorded} 모드로 쓰였는데 지금 {current} 모드로 시작하려 합니다. "
                "모의와 실전의 포지션·주문·손실 기준선이 섞이면 안 되므로 시작하지 않습니다. 모드마다 다른 DB 경로(DB_PATH)를 쓰세요")
    return None


def assert_order_allowed() -> None:
    """
    주문 직전 방어선. 실전 모드인데 확인값이 없으면 예외를 던진다.
    main() 을 거치지 않고 주문 함수가 직접 호출돼도 주문이 나가지 않게 한다.
    """
    error = live_guard_error(IS_MOCK, CONFIRM_LIVE)
    if error:
        raise RuntimeError(error)


def mask(value, keep: int = 4) -> str:
    """비밀값·계좌번호를 마스킹한다. 뒤 keep자리만 남기고 나머지는 *로 가린다."""
    if value is None:
        return ""
    text = str(value)
    if len(text) <= keep:
        return "*" * len(text)
    return "*" * (len(text) - keep) + text[-keep:]

# KIS 도메인 자동 전환
KIS_BASE_URL = (
    "https://openapivts.koreainvestment.com:29443"  # 모의투자
    if IS_MOCK
    else "https://openapi.koreainvestment.com:9443"  # 실전투자
)

# 필수 환경 변수 로드 및 검증
# KIS_APP_KEY    = os.getenv("KIS_APP_KEY")
# KIS_APP_SECRET = os.getenv("KIS_APP_SECRET")
# KIS_ACCOUNT_NO = os.getenv("KIS_ACCOUNT_NO")
# GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
# IS_MOCK에 따라 모의/실전 키 자동 선택 (단일 키 KIS_APP_KEY도 fallback 지원)
if IS_MOCK:
    KIS_APP_KEY    = os.getenv("KIS_MOCK_APP_KEY") or os.getenv("KIS_APP_KEY")
    KIS_APP_SECRET = os.getenv("KIS_MOCK_APP_SECRET") or os.getenv("KIS_APP_SECRET")
    KIS_ACCOUNT_NO = os.getenv("KIS_MOCK_ACCOUNT_NO") or os.getenv("KIS_ACCOUNT_NO")
else:
    KIS_APP_KEY    = os.getenv("KIS_REAL_APP_KEY") or os.getenv("KIS_APP_KEY")
    KIS_APP_SECRET = os.getenv("KIS_REAL_APP_SECRET") or os.getenv("KIS_APP_SECRET")
    KIS_ACCOUNT_NO = os.getenv("KIS_REAL_ACCOUNT_NO") or os.getenv("KIS_ACCOUNT_NO")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# API 키 누락 시 경고
if not KIS_APP_KEY:
    logging.getLogger("bot").warning("KIS_APP_KEY가 설정되지 않았습니다")
if not KIS_APP_SECRET:
    logging.getLogger("bot").warning("KIS_APP_SECRET이 설정되지 않았습니다")
if not KIS_ACCOUNT_NO:
    logging.getLogger("bot").warning("KIS_ACCOUNT_NO가 설정되지 않았습니다")
if not GEMINI_API_KEY and not IS_MOCK:
    logging.getLogger("bot").warning("GEMINI_API_KEY가 설정되지 않았습니다 (모의투자 시 무시)")

TARGET_TICKER      = os.getenv("TARGET_TICKER", "QQQ")
TARGET_TICKER_NAME = os.getenv("TARGET_TICKER_NAME", "QQQ")

# 해외주식 운용 여부. QQQ는 1주에 약 98만원이라 소액 자본에서는 매수가 불가능하다.
# 1회 매수 예산이 1주 가격보다 작으면 주문이 계속 스킵된다 (T07 사이징으로 완화).
# 실전투자(소액)는 기본값 False — 국내 ETF만 운용한다. 모의투자는 그대로 True.
_overseas_default = "False" if not IS_MOCK else "True"
IS_OVERSEAS_ENABLED   = os.getenv("IS_OVERSEAS_ENABLED", _overseas_default).lower() == "true"

# 국내 ETF (해외와 동시 운용)
IS_DOMESTIC_ENABLED   = os.getenv("IS_DOMESTIC_ENABLED", "True").lower() == "true"
# T07 정정: 379800 은 "TIGER 미국나스닥100" 이 아니라 **"KODEX 미국S&P500"** 다. (이전 문서의 "TR" 표기는 낡았다 — 2026-11 KIS 앱 표시명 기준, 분기 분배형)
# (나스닥100 ETF 는 379810 이다.) 매매 동작에는 영향이 없으나, 로그·문서에 종목명이
# 틀리면 사용자가 다른 종목을 사고 있다고 오해한다.
DOMESTIC_TICKER       = os.getenv("DOMESTIC_TICKER", "379800")
DOMESTIC_TICKER_NAME  = os.getenv("DOMESTIC_TICKER_NAME", "KODEX 미국S&P500")

# AI 분석용 뉴스 수집 (RSS, 콤마 구분으로 교체 가능)
NEWS_FEEDS = [
    u.strip() for u in os.getenv(
        "NEWS_FEEDS",
        "https://news.google.com/rss/search?q=nasdaq+stock+market&hl=en-US&gl=US&ceid=US:en,"
        "https://feeds.finance.yahoo.com/rss/2.0/headline?s=QQQ&region=US&lang=en-US",
    ).split(",") if u.strip()
]
NEWS_MAX_ITEMS   = int(os.getenv("NEWS_MAX_ITEMS", "10"))
NEWS_TIMEOUT_SEC = float(os.getenv("NEWS_TIMEOUT_SEC", "8"))

DIP_THRESHOLD          = float(os.getenv("DIP_THRESHOLD", "-1.5"))

# ── 보조지표 (RSI + 볼린저밴드, 눌림목 매매) ──────────────
USE_INDICATORS         = os.getenv("USE_INDICATORS", "True").lower() == "true"
RSI_PERIOD             = int(os.getenv("RSI_PERIOD", "14"))
RSI_OVERSOLD           = float(os.getenv("RSI_OVERSOLD", "30"))     # 이하면 매수 후보
RSI_OVERBOUGHT         = float(os.getenv("RSI_OVERBOUGHT", "70"))   # 이상이면 매도 후보
BB_PERIOD              = int(os.getenv("BB_PERIOD", "20"))
BB_NUM_STD             = float(os.getenv("BB_NUM_STD", "2.0"))
AI_SCORE_FLOOR         = int(os.getenv("AI_SCORE_FLOOR", "-50"))

# ── 진입 추세 필터 (T08 신규, 기본 꺼짐) ─────────────────
# 목표 전략(CLAUDE.md 표)은 "종가 > SMA(200)" 을 진입 필터로 둔다. 다만 **아직
# 검증되지 않았고**(T11 백테스트 대상), 켜면 SMA(200) 계산에 확정 봉 200개가
# 필요해 데이터가 부족한 동안 매수가 전부 보류된다. 그래서 기본은 꺼짐이다 —
# 켰을 때의 동작(= 데이터 부족 시 매수 보류)은 `strategy._entry_trend_ok` 참고.
ENTRY_TREND_FILTER_ENABLED = (
    os.getenv("ENTRY_TREND_FILTER_ENABLED", "false").strip().lower() == "true"
)
ENTRY_TREND_SMA_PERIOD = int(os.getenv("ENTRY_TREND_SMA_PERIOD", "200"))

# ── AI 점수 필터 (T08 신규, T10a 에서 기본 꺼짐) ────────
# 기본은 **꺼짐**이다(T10a). AI 점수는 아직 검증되지 않았고, 분석이 실패하면 0점(= 하한 통과)으로 바뀌던
# 문제가 있었다. 꺼 두면 점수를 매수 판단에 쓰지 않고 `ai_scores` 에 기록만 한다.
# `true` 로 켜면 점수 < AI_SCORE_FLOOR 이거나 점수를 못 받았을 때(분석 실패) `decide()` 가
# 신규 매수를 보류한다(청산은 계속).
AI_FILTER_ENABLED = os.getenv("AI_FILTER_ENABLED", "false").strip().lower() == "true"

# ── 이벤트 차단일 필터 (T10b, 기본 꺼짐) ──────────────
# 켜면 `NO_ENTRY_DATES` 에 적은 날(KST 달력일)에는 신규 매수를 하지 않는다. 청산은 계속된다.
# 형식은 쉼표로 구분한 `YYYY-MM-DD` 이다(형식 예시: NO_ENTRY_DATES=2026-01-02,2026-01-05).
# 켰는데 목록이 비었거나 해석할 수 없는 항목이 있으면 시작을 거부한다(`risk_config_error`).
# VERIFY: 어떤 날을 막을지는 사람이 정한다. 이 저장소에는 이벤트 일정 출처가 없고 날짜를 추측해 채우지 않는다.
EVENT_FILTER_ENABLED = os.getenv("EVENT_FILTER_ENABLED", "false").strip().lower() == "true"
NO_ENTRY_DATES = os.getenv("NO_ENTRY_DATES", "").strip()

# ── VIX 필터 (T10b, 기본 꺼짐) ────────────────────────
# 켜면 VIX 가 `VIX_ENTRY_MAX` 를 **넘을 때**(같으면 통과) 신규 매수를 하지 않고, 값이 없거나 관측일이 `VIX_MAX_AGE_DAYS`(달력일)보다
# 오래됐거나 미래이면 매수를 보류한다(모르면 사지 않는다). 청산은 계속된다. 값은 FRED `VIXCLS` 에서 받는다(`vix_feed.py`).
# 두 값에는 기본값이 없다 — 켰는데 비었거나 형식이 틀리면 시작을 거부한다(`risk_config_error`). 문자열로 읽어 시작 검증이 해석한다.
# VERIFY: FRED 값은 며칠 늦게 올라온다(2026-12-04 16:21 KST 에 마지막 관측일이 12-02). 임계값과 허용 나이는 측정한 뒤 사람이 정한다.
VIX_FILTER_ENABLED = os.getenv("VIX_FILTER_ENABLED", "false").strip().lower() == "true"
VIX_ENTRY_MAX = os.getenv("VIX_ENTRY_MAX", "").strip()
VIX_MAX_AGE_DAYS = os.getenv("VIX_MAX_AGE_DAYS", "").strip()

# ── 포지션 사이징 (T07: 위험 기준) ───────────────────────
# "총자산 × 비중" 방식은 1주 가격과 무관하게 예산이 정해져, 20만원에서
# 10% = 2만원 < 1주 2.3만원 → 0주가 됐다(CLAUDE.md "현재 알려진 문제").
# 이제 **위험 한도와 현금 한도 중 작은 쪽**으로 정수 주 수를 계산한다.
# 계산은 순수 함수 `sizing.compute_qty` 가 하고, trader 는 결과를 주문에 쓸 뿐이다.
#
# **아래 수치는 모두 검증 전 가설이다** (T11 백테스트로 확정).
# 1회 매매에서 감수할 최대 손실 (자산 대비 %). 손절 시 실제 손실이 이 값을 넘지 않게 수량을 정한다.
RISK_PER_TRADE_PCT     = float(os.getenv("RISK_PER_TRADE_PCT", "1.0"))

# 한 종목에 투입할 수 있는 최대 금액 (자산 대비 %). 위험 기준이 허용해도 이 선을 넘지 않는다.
MAX_POSITION_PCT       = float(os.getenv("MAX_POSITION_PCT", "45.0"))

# 동시 보유 종목 수 상한. 이 수에 도달하면 신규 진입을 막는다(청산은 계속 동작).
MAX_OPEN_POSITIONS     = int(os.getenv("MAX_OPEN_POSITIONS", "2"))

# 총 노출(보유 평가액 합계) 상한 (자산 대비 %). 현금이 남아도 이 선을 넘겨 사지 않는다.
MAX_TOTAL_EXPOSURE_PCT = float(os.getenv("MAX_TOTAL_EXPOSURE_PCT", "90.0"))

# 사용 자본 상한(원). **기본 0 = 상한 없음(실제 계좌 규모 그대로)**.
# 모의투자 계좌는 가상 1,000만원이라 실전 20만원과 규모가 다르다. 상한을 두면
# 모의투자에서도 실전과 같은 수량이 나와, 사이징·손절을 실전 규모로 검증할 수 있다.
# equity 와 cash 를 **둘 다** 이 값으로 제한한다 — 한쪽만 제한하면 남은 현금으로
# 상한을 넘겨 살 수 있다(sizing.apply_capital_cap 참고).
CAPITAL_CAP_KRW        = float(os.getenv("CAPITAL_CAP_KRW", "0"))

# ── 알림 (T09a) ─────────────────────────────────────────
# 둘 다 있어야 텔레그램으로 보낸다. 없으면 알림은 로그만 남긴다(no-op). 값은 출력·로그 금지.
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
TELEGRAM_CHAT_ID   = os.getenv("TELEGRAM_CHAT_ID", "").strip()

# 비상정지 파일 경로(T09a). 비우면 프로젝트 루트의 HALT. 상대경로는 프로젝트 루트 기준(작업 디렉터리와 무관).
# 이 파일이 있으면 매수·매도 모두 막힌다. 사람이 직접 지워야 풀린다.
HALT_FILE = os.getenv("HALT_FILE", "").strip()

# ── 손실 한도 (T09b) ────────────────────────────────────
# 기준 자본은 계좌 총자산이 아니라 CAPITAL_CAP_KRW 다. 모의계좌 잔고가 수천만 원이면 계좌 기준 %는 영원히 걸리지 않는다.
# 한도에 닿으면 RISK 중단(신규 매수만 차단, 청산은 계속)이 걸리고 사람이 `python -m risk resume` 으로 풀어야 한다.
# VERIFY: 기본값은 검증 전 가설이다. 20만원·2주 포지션이면 손절 1회가 약 1,400원이라
# 일일 3%(6,000원)는 5번째 손절, 낙폭 10%(20,000원)는 15번째 손절에서 걸린다. 모의 단계에서는 더 촘촘히 두길 권한다.
MAX_DRAWDOWN_PCT     = float(os.getenv("MAX_DRAWDOWN_PCT", "10.0"))
DAILY_LOSS_LIMIT_PCT = float(os.getenv("DAILY_LOSS_LIMIT_PCT", "3.0"))
# 중단 시 보유 포지션 처리. "hold"(그대로 둔다)만 구현됐다. "liquidate" 는 모의 서버에서 검증된 적 없는
# 전량 매도 경로라 시작 시 거부한다.
HALT_ACTION = os.getenv("HALT_ACTION", "hold").strip().lower()

# Gemini 요청 제한시간(초) (T09b). SDK 기본값을 알 수 없어 직접 건다 — 응답이 멈추면 main.job() 이 그 호출에서
# 기다리는 동안 손절을 포함한 매매 사이클이 실행되지 않는다. 429/503 재시도가 최대 3회라 최악의 경우 이 값의 약 3배가 걸린다.
GEMINI_TIMEOUT_SEC = float(os.getenv("GEMINI_TIMEOUT_SEC", "30"))

# 연속 사이클 오류 한도·UNKNOWN 주문 시한 (T09b-2c). 닿으면 RISK 중단(신규 매수만 차단, 청산은 계속)이 걸리고
# 사람이 `python -m risk resume` 으로 풀어야 한다.
# MAX_CONSECUTIVE_ERRORS: 매매 사이클이 이 횟수만큼 연속으로 대조·API·네트워크 오류로 실패하면 건다(1시간 주기라 5회 = 5시간).
# UNKNOWN_TIMEOUT_MINUTES: 응답 불명(UNKNOWN) 주문이 생성 후 이 시간(분) 이상 확정되지 않으면 건다.
#   ORDER_TIMEOUT_MINUTES(미체결 취소 시도 기준)와는 별개다. 기본 120분 = 1시간 주기 두 번.
# VERIFY: 기본값은 검증 전 가설이다.
MAX_CONSECUTIVE_ERRORS = int(os.getenv("MAX_CONSECUTIVE_ERRORS", "5"))
UNKNOWN_TIMEOUT_MINUTES = float(os.getenv("UNKNOWN_TIMEOUT_MINUTES", "120"))

# 확정 일봉 최신성 (T09b-6). 마지막 확정 봉이 직전 거래일보다 이 거래일 수를 넘겨 오래됐으면 신규 매수만 보류한다(청산은 계속).
# 0 = 직전 거래일 봉까지 있어야 매수한다. 0~5 만 허용하고 끌 수 없다(시작 검증).
# VERIFY: 기본값은 검증 전 가설이다. 일봉을 채우는 경로가 아직 사람이 넣는 CSV 뿐이라 매일 갱신하지 않으면 매수가 보류된다.
BARS_MAX_LAG_SESSIONS = int(os.getenv("BARS_MAX_LAG_SESSIONS", "0"))

# 모의 수동 주문 확인 도구 (T09c). 환경변수로 바꿀 수 없는 안전 상한이다(일부러 getenv 를 쓰지 않는다).
MANUAL_ORDER_MAX_QTY = 1
# 미리보기 뒤 확인 문장을 입력할 수 있는 시간(초). 이보다 늦으면 시세가 낡았다고 보고 보내지 않는다.
MANUAL_ORDER_CONFIRM_TIMEOUT_SEC = 90

# ── 스노우볼 전략 (균형 프로필) ──────────────────────────
# 매수: 종목당 하루 MAX_BUYS_PER_DAY회까지 분할 매수 (모든 회차 평단 대비 DIP_THRESHOLD 기준)
MAX_BUYS_PER_DAY       = int(os.getenv("MAX_BUYS_PER_DAY", "2"))
MIN_BUY_INTERVAL_HOURS = float(os.getenv("MIN_BUY_INTERVAL_HOURS", "2.0"))

# ── 청산 규칙 (T06: 부분 익절 폐기, 단순 규칙으로 대체) ───
# 판단은 `trader.evaluate_exit()` 순수 함수가 한다. I/O 를 하지 않으므로 테스트 가능하다.
# 청산은 **전량**이다 — 소액(1~4주)에서 분할은 `max(1, …)` 때문에 1주가 되어
# 비중이 사실상 무의미했다(CLAUDE.md "현재 알려진 문제"). 부분 익절은 없앴다.
#
# **아래 수치는 모두 검증 전 가설이다** (T11 백테스트로 확정). 근거 없이 조정하지 말 것.

# 목표가 도달 시 전량 익절. 0 이하면 비활성.
TAKE_PROFIT_PCT = float(os.getenv("TAKE_PROFIT_PCT", "3.0"))

# 손절: 이 값 이하면 전량 매도. 0 이하면 비활성.
STOP_LOSS_PCT = float(os.getenv("STOP_LOSS_PCT", "-3.0"))

# ATR 기반 손절. `STOP_LOSS_ATR_MULT` 가 0 이면 끔(고정 % 만 사용).
# 켜면 **고정 %와 ATR 기반 중 더 넓은 쪽**을 쓴다 — 변동성이 크면 손절 폭을 넓혀
# 정상적인 흔들림에 손절당하는 것을 줄인다.
# ATR 손절선(%) = -(ATR / 진입가) × 100 × 배수. ATR 을 모르면 고정 % 만 쓴다.
STOP_LOSS_ATR_MULT = float(os.getenv("STOP_LOSS_ATR_MULT", "0"))
ATR_PERIOD         = int(os.getenv("ATR_PERIOD", "14"))

# 보유 거래일 초과 시 전량 청산. 0 이하면 비활성.
# 거래일 계산은 `market_calendar.trading_days_between`(T05)을 쓴다 — 휴장일을 세지 않는다.
MAX_HOLD_TRADING_DAYS = int(os.getenv("MAX_HOLD_TRADING_DAYS", "7"))

# 트레일링 스톱. 진입 후 고점(peak_price_since_entry) 대비 `TRAILING_GAP_PCT` 만큼
# 밀리면 전량 청산한다. 수익이 `TRAILING_ACTIVATE_PCT` 를 넘은 뒤에만 켜진다.
# 고점 갱신은 사이클마다 하고, 갱신에 실패해도 매도 판단은 계속한다.
TRAILING_STOP_ENABLED = os.getenv("TRAILING_STOP_ENABLED", "false").strip().lower() == "true"
TRAILING_ACTIVATE_PCT = float(os.getenv("TRAILING_ACTIVATE_PCT", "2.0"))
TRAILING_GAP_PCT      = float(os.getenv("TRAILING_GAP_PCT", "1.0"))

# 과매수 청산(RSI ≥ RSI_OVERBOUGHT AND 종가 ≥ BB 상단). T05 까지 기본 동작이었으나
# T06 에서 **기본 꺼짐**으로 내렸다 — 검증되지 않은 신호이고, 목표가·손절과
# 겹치면 "왜 팔렸는지"가 흐려진다. 켜려면 명시적으로 설정한다.
OVERBOUGHT_EXIT_ENABLED = os.getenv("OVERBOUGHT_EXIT_ENABLED", "false").strip().lower() == "true"

# ── 청산 주문 유형 (T06) ─────────────────────────────────
# 중요: `cancel_order` 가 아직 미구현(T04b)이라 **체결되지 않은 매도 주문을 취소할 수 없다.**
# 그래서 손절·시간청산은 반드시 체결되어야 하는 주문이므로 **시장가**로 낸다.
# 지정가로 내면 가격이 안 맞아 미체결로 남고, 취소도 못 해 포지션이 그대로 남는다.
#
# 목표가 익절은 지정가를 허용한다 — 목표가에 닿았을 때만 체결되면 되고,
# 미체결로 남아도 손실이 아니라 기회비용이다. 다만 미체결 주문은 그 종목의
# 신규 주문을 막으므로(`ORDER_TIMEOUT_MINUTES` 초과 시 취소 시도 → 실패 시 차단)
# 사람이 확인해야 한다.
#
# 값은 `kis_domestic` 의 ORD_DVSN: "00" 지정가 / "01" 시장가 (docs/kis_api_fields.md §1).
EXIT_ORDER_TYPE_STOP_LOSS = os.getenv("EXIT_ORDER_TYPE_STOP_LOSS", "market").strip().lower()
EXIT_ORDER_TYPE_TIME_EXIT = os.getenv("EXIT_ORDER_TYPE_TIME_EXIT", "market").strip().lower()
EXIT_ORDER_TYPE_TAKE_PROFIT = os.getenv("EXIT_ORDER_TYPE_TAKE_PROFIT", "limit").strip().lower()
# 트레일링·과매수 청산도 체결이 우선이다(추세가 꺾였다는 판단이므로).
EXIT_ORDER_TYPE_TRAILING = os.getenv("EXIT_ORDER_TYPE_TRAILING", "market").strip().lower()
EXIT_ORDER_TYPE_OVERBOUGHT = os.getenv("EXIT_ORDER_TYPE_OVERBOUGHT", "market").strip().lower()

# 모의/실전 토큰 캐시 충돌 방지
TOKEN_CACHE_FILE = "token_cache_mock.json" if IS_MOCK else "token_cache_real.json"
LOG_FILE         = "logs/bot.log"

# ── 상태 저장소 (T03) ────────────────────────────────────
# 표준 sqlite3 파일. `data/` 는 .gitignore 대상이라 커밋되지 않는다.
DB_PATH = os.getenv("DB_PATH", "data/bot.db")

# 브로커 잔고와 DB 포지션이 어긋날 때 자동 보정 여부.
# 기본 false(자동 보정 안 함 + 신규 매매 중단). true 일 때만 브로커 값으로 덮어쓴다.
# VERIFY: 자동 보정을 켜면 봇이 만든 포지션이 아닌 것까지 DB 에 편입된다.
#         소액 실전에서는 "중단하고 사람이 확인"이 더 안전하다고 보고 기본을 false 로 두었다.
RECONCILE_AUTOFIX = os.getenv("RECONCILE_AUTOFIX", "false").strip().lower() == "true"

# ── 주문 실행 (T04) ──────────────────────────────────────
# 주문 유형. limit(지정가) / market(시장가). 기본 지정가.
# 시장가는 체결은 잘 되지만 슬리피지를 통제할 수 없어 기본을 지정가로 둔다.
ORDER_TYPE = os.getenv("ORDER_TYPE", "limit").strip().lower()

# 지정가 주문 시 현재가에서 몇 호가(틱) 떨어진 가격으로 낼지.
# 매수는 현재가 + N틱(체결 가능성↑), 매도는 현재가 - N틱. 0이면 현재가 그대로.
# T04b: 기본값을 1 → 0 으로 내렸다. 국내 호가 단위표(kis_domestic._TICK_TABLE)가
#        일반 주식 호가표인지 ETF 호가표인지 근거를 찾지 못했다. 틱을 옮기지 않으면
#        그 표가 틀려도 주문에 영향이 없다. 표가 확인되면 1 이상으로 올린다.
# VERIFY: ETF 호가 단위표 근거 미확인 (docs/kis_api_fields.md "이 파일에 없는 것").
ORDER_PRICE_TICKS = int(os.getenv("ORDER_PRICE_TICKS", "0"))

# 미체결 주문을 이 시간(분)까지 기다렸다가 취소한다. 0 이하면 자동 취소 비활성.
ORDER_TIMEOUT_MINUTES = float(os.getenv("ORDER_TIMEOUT_MINUTES", "30"))

# ── 백테스트 체결 가정 (T08) ─────────────────────────────
# 신호는 **확정 종가**(전일까지)로 내고 주문은 장중에 낸다. 백테스트에서 "그 주문이
# 어느 가격에 체결됐다고 볼 것인가"를 명시하는 값이다. 실전 판단에는 쓰이지 않는다.
#   next_open (기본): 신호 다음 거래일 **시가**에 체결됐다고 가정한다.
#                     확정 종가로 판단하고 다음 날 시가에 사는 실제 순서와 가장 가깝다.
#   close           : 신호가 나온 봉의 **종가**에 체결됐다고 가정한다(낙관적).
#   next_close      : 다음 거래일 종가에 체결됐다고 가정한다(보수적).
# # VERIFY: 세 가정의 차이가 T11 백테스트 결과를 얼마나 바꾸는지 확인하지 않았다.
BACKTEST_FILL_MODEL = os.getenv("BACKTEST_FILL_MODEL", "next_open").strip().lower()

# 주문 가능 구간 (T05 `market_calendar.is_order_window` 가 판정). 문서화용 값이다 —
# 판단(`strategy.decide`)은 주문 시각을 보지 않고, 주문 여부는 `main.py` 가 시장
# 캘린더로 먼저 막는다. "신호는 장 마감 후 확정 종가로, 주문은 다음 날 이 구간에"라는
# 순서를 코드 밖에서도 확인할 수 있게 남긴다.
ORDER_WINDOW = "regular_session_with_margins"

# ── 시장 캘린더 (T05) ────────────────────────────────────
# 정규장 판정은 `market_calendar` 가 exchange_calendars(XKRX/XNYS) 로 한다.
# 휴장일 표를 직접 만들지 않는다 — 매년 갱신을 잊으면 휴장일에 주문을 내게 된다.

# 주문 안전 마진 (분). 개장 후 이 시간이 지나야, 마감 전 이 시간 안에는 주문하지 않는다.
# 1시간 주기 스케줄러가 개장 직후·마감 직전에 걸리는 것을 막는다.
#   2026-10-13 15:33 KST(국내 마감 3분 전) 같은 거부가 이 값으로 걸러진다.
# SKIP_CLOSE_MINUTES 는 **그날의 실제 마감** 기준이다 — 반일장(13:00 ET)에서는
# 13:00 기준 10분 전(12:50 ET)부터 주문하지 않는다.
SKIP_OPEN_MINUTES = int(os.getenv("SKIP_OPEN_MINUTES", "10"))
SKIP_CLOSE_MINUTES = int(os.getenv("SKIP_CLOSE_MINUTES", "10"))

# 라이브러리가 모르는 **임시 휴장일** 보완 목록. 시장 이름은 "KRX" / "US".
# 예: EXTRA_HOLIDAYS={"KRX": ["2026-06-03"], "US": ["2026-11-27"]}
# 형식은 "YYYY-MM-DD" 문자열 목록이며, 해석할 수 없는 값은 예외로 막는다
# (오타 하나로 휴장일 차단이 무력화되면 안 된다).
# VERIFY: 기본값은 빈 목록이다. 실제 임시 휴장일은 거래소 공지로 사람이 채워야 한다.
EXTRA_HOLIDAYS: dict = {}