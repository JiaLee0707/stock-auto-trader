# 모듈 구조 (AGENTS.md에서 이동)

## 모듈 구조 (T10b 시점으로 갱신)
```
config.py         설정(env 엄격 파싱), assert_order_allowed()·live_guard_error(), mask(), bot_mode_error()(DB 모드 판정, 순수). 옛 설정명 경고
db.py             sqlite3 상태 저장소(positions·orders·equity_log·kv·halt_events·realized_pnl·ai_scores). 마이그레이션 현재 v5. DB 모드 기록(verify_bot_mode·has_state_history, kv `bot_mode`)
state.py          DB 기반 상태(당일 매수 횟수·시각), 지연 프록시 bot_state
reconcile.py      브로커↔DB 대조, 중단 플래그(halt_trading(kind=STATE|RISK)·resume_trading·halt_events 이력)
risk.py           킬스위치 게이트(cycle_gate·assert_order_permitted·TradingHalted), HALT 파일, 재개 CLI(python -m risk), 손실 한도(evaluate_loss_limits·compute_bot_equity·evaluate_and_enforce), 연속 오류(ErrorStreak)·UNKNOWN 시한(enforce_unknown_deadline)
notifier.py       텔레그램 알림. 설정 없으면 no-op, 실패해도 예외를 던지지 않고 토큰은 로그에 남기지 않음
errfmt.py         예외 요약 exc_summary(exc) — 타입·HTTP 상태(100~599)·프로젝트 안 마지막 프레임 위치·원인 체인 타입만 돌려줌(예외 문구를 읽지 않음). 표준 라이브러리만 import. 로그·DB 사유에는 `{e}` 대신 이것을 씀
models.py         frozen dataclass(MarketSnapshot·PositionView·AccountView·DayCounters·Decision)와 HOLD 사유 상수
strategy.py       decide() — 매수·청산·수량 판단의 단일 진입점 (순수 함수)
entry_filters.py  이벤트 차단일·VIX 진입 필터의 순수 판정(event_block·vix_block)과 KST 날짜(kst_date)·설정 문자열 해석(parse_date_list·parse_positive_float/int). I/O·시계·설정을 읽지 않고, 켜져 있는데 입력이 없거나 이상하면 차단. decide()가 신호 뒤 이벤트→VIX→AI 순서로 부름(T10b)
exit_rules.py     evaluate_exit() — 청산 규칙 (순수 함수)
sizing.py         compute_qty() — 수량 계산·자본 상한 (순수 함수)
indicators.py     rsi/bollinger/sma/atr (순수) + fetch_closes/evaluate_or_none (I/O)
history.py        일봉 CSV 캐시(data/bars), get_confirmed_bars(당일 미확정 봉 제외)
bars_update.py    국내 일봉 갱신 도구(python -m bars_update [--write]). KIS 일봉(원주가)을 받아 history 캐시 뒤에 이어 붙임. 기본은 미리보기, 모의 전용, 조회만(주문·DB 없음), 겹치는 날짜의 종가가 하나라도 다르면 쓰지 않음(T11a)
market_calendar.py  exchange_calendars 래퍼 — 개장·휴장·주문 구간(안전 마진)
kis_overseas.py   KIS 해외 API. request_read(재시도 가능)/request_order(재시도 없음), _request는 조회용 하위 호환 별칭
kis_domestic.py   KIS 국내 API. order_body/send_order/get_order_status/get_all_holdings, cancel_order 미구현
ai_analyzer.py    KIS 시세 + FRED VIX + RSS 뉴스 → Gemini 점수(-100~100). 실패는 점수 None + status(OK·FAILED·NOT_CONFIGURED)로 알리고 예외를 올리지 않음(T10a)
vix_feed.py       FRED VIXCLS CSV 에서 최신 VIX 한 건(VixObservation)을 받는 조회. 네트워크는 여기서만, 요청 한 번·재시도 없음, 형식이 어긋나면 VixFeedError. 필터를 켠 경우에만 trader._make_vix_source 가 부름. ai_analyzer 의 VIX 조회와는 별개(T10b)
trader.py         오케스트레이션: 수집→reconcile→손실 한도 평가(_make_loss_guard)→일봉 최신성 점검(_make_bars_guard)→VIX 조회(_make_vix_source, 필터를 켠 경우만)→decide()→_submit_order→_settle_order. 판단 코드는 넣지 않음. main.job() 이 대조 앞에서 부르는 settle_open_orders_before_reconcile(열린 국내 주문의 체결 정산, 조회일은 주문 생성일)도 여기에 있음
manual_order.py   모의 전용 수동 주문 확인 도구(python -m manual_order buy|sell [--market]|settle). 전송은 `_submit_order` 한 곳, 기본은 미리보기, 1주·지정가(매도에 한해 --market 으로 시장가)
main.py           1시간 스케줄러. 시작 시 DB 검증·가드(_verify_db_mode: 이 DB 를 쓴 모드와 다르면 종료), 사이클마다 열린 국내 주문 체결 정산(settle_open_orders_before_reconcile)→reconcile→UNKNOWN 시한 점검→정규장 구간 판정→run_trading_cycle. 연속 사이클 오류 집계(_cycle_failed)
```
미사용(T09b 시점): `broker.py`(어댑터 — `_run_cycle`이 받기만 하고 호출하지 않음), `trader._check_sell`(운영 호출 없음, 테스트만 부름). T12에서 통합·삭제를 결정합니다.

예외 문구 규약(T09b-5): `tests/test_exc_leak_scan.py` 가 루트 `*.py`(errfmt.py 제외)를 AST 로 검사해 예외 문구가 로그·DB 사유로 새는 코드를 막습니다. 메시지를 이 프로젝트 코드가 만드는 예외(`SAFE_HANDLER_TYPES`: TradingHalted·DuplicateOrderBlocked·EquityUnavailable·DatabaseUnavailable·BaselineError·FetchError·RowError)를 잡는 핸들러만 `{e}` 를 쓸 수 있습니다.

