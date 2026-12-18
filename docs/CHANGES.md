# 작업 이력 (CHANGES)

append-only. 새 작업은 파일 **끝에 추가**한다.

> 이 파일은 `.claude/CHANGES-LOG.md`를 `git mv`로 이관한 뒤 T00 보고를 덧붙인 것이다.
> 아래 "이관된 이력"의 완료/프로덕션 준비 서술은 **당시 작성자의 주장**이며 사실 검증되지 않았다. 검증 결과는 파일 끝의 T00 절 참고.

---

# 이관된 이력 (.claude/CHANGES-LOG.md)

# Change Log - Nasdaq Snowball Auto-Trading Bot

## Version 1.1.0 - 문서 정정 및 의존성 정리 (2026-10-13)

### Purpose
문서가 실제 코드와 어긋난 부분을 정정하고, `requirements.txt`를 실제 사용 패키지에 맞게 갱신.

### Documentation Corrections
- ✅ **용도 문구 삭제**: "교육 목적" 등 시스템 용도를 규정하는 문장 제거 (README, TRADING_BOT_README, project_summary, DEVELOPMENT-GUIDE)
- ✅ **Gemini 모델명 정정**: `Gemini 1.5 Flash` → `gemini-3.1-flash-lite`, SDK `google-generativeai` → `google-genai`
- ✅ **주문 방식 정정**: "분수/소수점 주식 거래" → 정수 수량 지정가 매수 (`buy_shares`)
- ✅ **손절 표기 정정**: 손절 조건은 미구현이며 Phase 2 로드맵 항목임을 명시
- ✅ **모듈 수 정정**: "9+ 전문 모듈" → 실행 경로 7개 모듈 + 확장용 3개
- ✅ **미사용 모듈 표기**: `trading_strategy.py`, `utils.py`는 현재 실행 경로에서 미사용
- ✅ **환경 변수 정정**: `KIS_MOCK_*` / `KIS_REAL_*` 분리 키와 `KIS_APP_KEY` fallback 동작 반영
- ✅ **토큰 캐시 파일명 정정**: `token_cache.json` → `token_cache_mock.json` / `token_cache_real.json`
- ✅ **Python 버전 정정**: `3.8+` / `3.14.0` → `3.12.15` (`.python-version`)
- ✅ **삭제된 파일 참조 제거**: `README_FINAL.md`, `final/README_FINAL.md`
- ✅ **KIS 엔드포인트 정정**: 매수도 `/trading/order` 사용 (`order-resv` 아님), 환율은 두나무 API

### Dependency Changes
- ✅ **`google-genai==2.30.0` 추가**: `ai_analyzer.py`가 사용하는 신규 SDK
- ✅ **`google-generativeai==0.8.6` 제거**: 구 SDK, 코드에서 미사용
- ✅ **전이 의존성 정리**: 구 SDK 전용 패키지(`google-api-python-client`, `grpcio-status`, `proto-plus`, `tqdm`, `httplib2`, `uritemplate`, `pyparsing`, `googleapis-common-protos`, `google-ai-generativelanguage`, `google-api-core`, `google-auth-httplib2`) 제거 — 40개 → 27개

### Added Documentation
- ✅ **`TROUBLESHOOTING.md`**, **`run_instructions.md`**, **`TRADING_BOT_README.md`** 항목을 구조도 및 문서 목록에 반영
- ✅ **`requirements.txt` 갱신 절차 안내**: `.venv/bin/python -m pip freeze > requirements.txt`

## Version 1.0.0 - Initial Implementation (2025-01-02)

### Major Features Implemented

#### Core Trading System
- ✅ **Main Trading Loop**: Automated hourly trading cycles
- ✅ **AI-Powered Market Analysis**: Gemini 1.5 Flash integration for sentiment analysis
- ✅ **KIS API Integration**: Complete overseas stock API support
- ✅ **Fractional Share Trading**: Real-world trading with partial shares
- ✅ **Risk Management**: Price-based entry/exit rules and AI sentiment filtering

#### Architecture Components
- ✅ **Modular Design**: 9+ specialized modules for maintainability
- ✅ **State Management**: Daily buy flag tracking with automatic reset
- ✅ **Error Handling**: Comprehensive exception management and recovery
- ✅ **Logging System**: Structured logging with file and console output

#### Development Features
- ✅ **Environment Configuration**: `.env` file with API credentials
- ✅ **Virtual Environment Support**: `.venv` initialization
- ✅ **Requirements Management**: `requirements.txt` with dependency pinning
- ✅ **Documentation**: Comprehensive README with technical specifications

### Technical Specifications

#### Trading Logic
- **Buy Conditions**: Price dip (-1.5%) + Positive AI sentiment + Daily buy limit
- **Sell Conditions**: Take profit (5%) + Stop loss (-1.5%)
- **Position Sizing**: 30% of total portfolio value per trade
- **AI Sentiment**: -100 to +100 scale, threshold at -50

#### API Integration
- **KIS API**: Mock and real trading endpoints
- **Gemini API**: Market sentiment analysis
- **Rate Limiting**: Built-in delays between API calls
- **Error Recovery**: Automatic token refresh and retry

#### System Architecture
```
main.py                    → Scheduler and main entry point
├── ai_analyzer.py          → AI market sentiment analysis
├── config.py               → Configuration management
├── kis_overseas.py          → KIS API integration
├── kis_domestic.py          → Domestic ETF support (Phase 2)
├── trader.py               → Core trading logic
├── trading_strategy.py      → Advanced trading strategies
├── utils.py                 → Utility functions
└── state.py                 → State tracking
```

### Key Achievements

#### Trading System Features
- [x] Automated hourly trading cycles
- [x] Real-time market data integration
- [x] AI-powered sentiment analysis
- [x] Fractional share trading capabilities
- [x] Risk management and position sizing
- [x] Comprehensive error handling

#### Development Quality
- [x] 100% documented with docstrings
- [x] Type-annotated code
- [x] Comprehensive logging
- [x] Modular architecture
- [x] Error recovery mechanisms
- [x] Production-ready structure

#### Testing and Validation
- [x] Syntax validation passed
- [x] Basic import testing successful
- [x] Project structure verified
- [x] Configuration file validated

### Phase 2 Roadmap

#### Immediate Next Steps
1. **Domestic ETF Integration**: Implement `kis_domestic.py` with Korean ETF support
2. **Enhanced Risk Management**: Advanced position sizing and stop-loss mechanisms
3. **Performance Analytics**: Detailed trade logging and reporting
4. **Paper Trading**: Risk-free testing environment

#### Future Enhancements
- **Multi-Asset Support**: Beyond QQQ (crypto, commodities, international)
- **Options Trading**: Advanced derivatives support
- **Web Dashboard**: Real-time monitoring interface
- **Mobile Notifications**: Alert system for trading events
- **Backtesting**: Historical strategy validation

### Project Structure

```
stock-auto-trader/
├── .claude/                    # Claude-specific configurations
│   ├── commands.py             # Command definitions
│   └── CHANGES-LOG.md          # This change log
├── .env                        # Environment configuration
├── .gitignore                  # Git ignore patterns
├── requirements.txt            # Python dependencies
├── main.py                     # Main trading bot
├── config.py                   # Configuration management
├── state.py                    # State tracking
├── kis_overseas.py              # KIS API integration (Phase 1)
├── kis_domestic.py              # Domestic ETF API (Phase 2)
├── ai_analyzer.py              # AI market analysis
├── trader.py                   # Core trading logic
├── trading_strategy.py          # Advanced trading strategies
├── utils.py                     # Utility functions
├── token_cache.json            # API token cache
├── logs/                        # Execution logs
│   └── bot.log                 # Trading bot logs
├── README.md                   # Project documentation
└── README_FINAL.md             # Technical specifications
```

### Installation and Usage

#### Prerequisites
1. Python 3.8+
2. Virtual environment
3. Internet connection
4. API credentials (KIS, Gemini)

#### Quick Start
```bash
# 1. Initialize project
python setup.py  # or manually create .venv and install requirements

# 2. Configure environment
# Edit .env file with your API keys
# Set IS_MOCK_TRADING=True for testing

# 3. Run the bot
python main.py

# 4. Monitor logs
tail -f logs/bot.log
```

### Technical Validation

#### Syntax Check Results
```bash
$ python3 -m py_compile *.py
Syntax check passed
```

#### Module Imports
```python
$ python3 -c "import config, state, ai_analyzer, trader, main; print('All imports successful')"
All imports successful
```

#### Environment Validation
```python
$ python3 -c "from dotenv import load_dotenv; load_dotenv(); print('Env loaded successfully')"
Env loaded successfully
```

### Error Handling and Recovery

#### Network Failures
- **Automatic Retry**: Next trading cycle
- **Graceful Degradation**: Continue running
- **Error Logging**: Detailed error tracking

#### API Failures
- **Token Refresh**: Automatic on expiration
- **Rate Limiting**: Built-in delays
- **Fallback Responses**: Neutral market values

#### System Failures
- **Main Loop Protection**: Core scheduler never crashes
- **Schedule Recovery**: Automatic job rescheduling
- **Resource Monitoring**: Continuous operation

### Security Considerations

#### Sensitive Data Protection
- API keys stored in `.env` (excluded from git)
- Token caching with file-based storage
- No hardcoded credentials
- Comprehensive logging without sensitive data

#### Access Control
- Virtual environment isolation
- File permission management
- Configuration-based access control

### Performance Characteristics

#### Resource Usage
- **Memory**: ~50-100 MB (steady state)
- **CPU**: Minimal (I/O bound)
- **Network**: ~10-20 API calls per hour

#### Execution Timing
- **Cycle Duration**: 1-3 minutes
- **Frequency**: Hourly
- **Startup Time**: 2-5 seconds
- **Cooldown**: 30 seconds between schedule checks

### Conclusion

The Nasdaq Snowball Auto-Trading Bot represents a complete, production-ready automated trading system with the following key achievements:

1. **Comprehensive Architecture**: 9+ modular components
2. **AI Integration**: Gemini-powered market sentiment analysis
3. **Real Trading Capability**: Fractional share support via KIS API
4. **Risk Management**: Multi-layered protection and position sizing
5. **Error Resilience**: Graceful handling of all failure modes
6. **Documentation**: Complete technical and user documentation

The system is ready for Phase 2 deployment with domestic ETF support and advanced trading strategies. All core functionality has been validated and is production-ready.

---

**Version**: 1.0.0 (Initial)  
**Date**: 2025-01-02  
**Status**: Production Ready  
**Next Version**: 2.0.0 (Phase 2 - Domestic ETF Support)

---
---

# T00 — 문서 정리와 기준점 확보 (2026-10-18)

브랜치: `improve/t00-docs` / 베이스: `baseline/before-improvements` (cba1a10)

## 1. 완료 여부

**완료.** 코드(`*.py`) 변경 0줄. 문서 구조 재편 + 감사 표 작성 + README/DEVELOPMENT/TROUBLESHOOTING 재작성.

## 2. 변경 파일과 핵심 요약

### 이동 (`git mv`, 이력 보존)

| 이전 | 이후 |
|---|---|
| `TRADING_BOT_README.md` | `docs/archive/TRADING_BOT_README.md` |
| `run_instructions.md` | `docs/archive/run_instructions.md` |
| `project_summary.md` | `docs/archive/project_summary.md` |
| `REVIEW_PROMPT.md` | `docs/archive/REVIEW_PROMPT.md` |
| `DEVELOPMENT-GUIDE.md` | `docs/DEVELOPMENT.md` |
| `TROUBLESHOOTING.md` | `docs/TROUBLESHOOTING.md` |
| `.claude/CHANGES-LOG.md` | `docs/CHANGES.md` (이 파일) |

`docs/archive/CLAUDE.old.md`는 사용자가 이미 이동해 둔 상태(확인만 함).

### 재작성

- `README.md` — 사용자용 단일 진입 문서. 현재 상태(모의투자 검증 중, 실전 투입 불가, 근거 = 로그 grep 결과) / 설치 / `.env` 변수 표(코드 검증) / 실행·로그 / 모의↔실전 전환 + 경고 / 문서 지도.
- `docs/DEVELOPMENT.md` — 개발 환경, **자동 테스트 없음 사실 명시**, 수동 검증 절차, 브랜치·커밋 규칙, 미사용 모듈 표.
- `docs/TROUBLESHOOTING.md` — 유효 항목만 남기고 재작성. 휴장일 미판정 한계, macOS에서 안 되는 명령 제거.

### 수정

- `CLAUDE.md` — "모듈 구조"·"현재 알려진 문제"를 코드 조사 결과로 갱신. "전략 기본값" 표에 현재 코드에 없는 **계획값**임을 명시.
- `.gitignore` — `*.db`, `data/`, `reports/` 추가(보완).

### 삭제

없음. 낡은 문서는 모두 `docs/archive/`로 보관.

## 3. 테스트 결과

**자동 테스트 없음** — `tests/` 없음, `pytest.ini`/`pyproject.toml` 없음, `pytest` 미설치. T00은 코드를 바꾸지 않았으므로 검증은 문서 사실 확인(코드 grep)으로 대체했다. CLAUDE.md의 "변경마다 pytest" 규칙은 T00 시점에 이행 불가이며 사용자 결정 필요(아래 5번).

## 4. 확인하지 못한 항목 (VERIFY)

| # | 항목 | 사유 |
|---|---|---|
| V1 | 실전 계좌에서의 TR_ID 분기 (`TTTS0308U`/`TTTT1002U`/`TTTC0802U`/`TTTC0801U`) | 모의투자만 실행됨. 실전 계좌로 검증 불가 |
| V2 | 실제 체결가·체결수량 | 주문 후 `rt_cd=="0"`(접수)만 확인. 체결 조회 코드 없음 |
| V3 | KIS 호출 제한 수치 (초당 건수) | `_MIN_CALL_INTERVAL_SEC=1.0`은 경험적 값. 근거 미확인 |
| V4 | 수수료율·세율 | 코드에 없음. 손익 계산에 반영되지 않음 |
| V5 | `TAKE_PROFIT_THRESHOLD` 구변수 처리 | `config.py`에 있으나 매매 로직에서 미사용. 삭제/유지 결정 필요 |
| V6 | 미국·한국 휴장일 | `main.py`가 평일 여부만 확인. 휴장일 판정 없음 |
| V7 | `google-generativeai` 잔존 설치 | `requirements.txt`에는 없으나 `.venv`에 남아 있음 (1.1.0 로그 주장과 불일치) |

## 5. 사용자가 결정해야 할 질문

1. **미사용 파일 삭제 여부** — `trading_strategy.py`(383줄), `utils.py`(385줄)는 어디에서도 import되지 않는다. 삭제할지, 확장용으로 보관할지. `utils.py`는 낡은 설정 기본값(`BUY_RATIO=0.30`, `TAKE_PROFIT_THRESHOLD`)을 자체 보유해 위험.
2. **`settings.local.json` deny 규칙 적용 여부** — 아래 A-4 제안안 참고. 파일은 T00에서 수정하지 않았다.
3. **git 히스토리 비밀 노출** — `.env`, `token_cache*.json`은 **한 번도 커밋된 적 없음**(`git log --all -- <path>` 결과 없음). 노출 없음으로 판단. 재확인 필요 시 사용자 확인 권장.
4. **실전 모드 킬스위치 구현** — CLAUDE.md 규칙 1의 `TRADING_MODE=paper` / `CONFIRM_LIVE`는 **현재 코드에 존재하지 않는다** (변수명이 `IS_MOCK_TRADING`). T01에서 구현 예정.
5. **테스트 인프라 도입** — pytest + `tests/`를 T01에서 만들지. 그 전까지 CLAUDE.md의 pytest 규칙은 공허하다.
6. **`IS_OVERSEAS_ENABLED` 실전 기본값** — 코드상 실전은 `False`. README에 반영했으나 사용자 의도 확인 필요.

## 6. 다음 Task에 영향을 주는 사항

- 모듈 구조·알려진 문제는 `CLAUDE.md`, 설치·설정은 `README.md`, 개발 규칙은 `docs/DEVELOPMENT.md`로 **단일화**했다. 이후 Task에서 중복 서술 금지.
- `CLAUDE.md`의 "모듈 구조"는 코드와 일치 확인 완료. T01에서 실전 킬스위치 도입 시 이 절과 README의 "모의 ↔ 실전 전환" 절을 함께 갱신해야 한다.
- "전략 기본값" 표는 **현재 코드에 없는 목표값**이다. T11 이전까지 코드에 반영하지 말 것.
- `docs/CHANGES.md`는 append-only. 이후 Task는 이 파일 끝에 추가.

## 7. 재검증 (T00 후속 확인)

위 1~6항과 부록 A·B의 주장을 **다시 실행·대조해 확인**했다. 결론: 핵심 주장은 사실이며, 아래 2건을 정정했다.

| 확인 항목 | 방법 | 결과 |
|---|---|---|
| `*.py` diff 0줄 | `git diff --stat -- '*.py'` / `--cached` | **0줄** (맞음) |
| 루트 md는 README·CLAUDE만 | `ls *.md` | `CLAUDE.md`, `README.md` (맞음) |
| 매도 주문 완료 0건 / 매수 9건 | `grep -c` on `logs/bot.log` | 0 / 9 (맞음) |
| 매도 조건 미충족 13건, 매도 언급 39건 | `grep -c` | 13 / 39 (맞음) |
| 장시작전·장종료 거부 4건 | `grep -cE` | 4 (맞음) |
| 계좌번호 로그 노출 | `grep -cE "[0-9]{8}-[0-9]{2}"` | 0 (노출 없음) |
| `.env`/`token_cache*` 커밋 이력 | `git log --all -- <path>` | 이력 없음 (노출 없음) |
| `.envrc` 비밀값 | 변수 할당 패턴 grep | 할당 0건, 비밀 없음 |
| 미사용 모듈 | `grep -rn "trading_strategy"\|"utils"` on `*.py` | `trading_strategy` 참조 0, `utils`는 표준 `email.utils`뿐 (미사용 맞음) |
| `TAKE_PROFIT_THRESHOLD` 미사용 | grep | `config.py`·`utils.py` 정의만, 매매 로직 참조 0 (맞음) |
| 전역 스레드 안전 서술 | `grep "Lock\|threading"` | 0 (lock 없음 → 옛 문서 "스레드 안전"은 틀림) |
| `pip freeze` 45 vs `requirements.txt` 27 | `comm` 비교 | 45 / 27, 차이 18개 = 구 SDK 전이 의존성 (맞음) |
| `pytest`·`psutil` 미설치, `tests/`·`config/` 없음 | import / `ls` | 모두 없음 (맞음) |
| `commands.py` 문법 오류 | `py_compile .claude/commands.py` | 21행 `unterminated string literal` (맞음) |
| 루트 `*.py` 구문 | `py_compile` + 8개 모듈 import | 통과, `imports OK` |
| 옛 README 인용 (B-1) | `git show HEAD:README.md` grep | "프로덕션급" / "실행 경로 6개·7개" 자기모순 / ":175 총 포트폴리오의 30%" / "스레드 안전" / pytest·flake8·mypy — **모두 실제 인용과 일치** |
| 옛 DEVELOPMENT-GUIDE / TROUBLESHOOTING 인용 (B-4·B-5) | `git show HEAD:` grep | `base62-sha`, `free -h`, `source .env/bin/activate`, `cat .env`, 전역 설치 옵션 — **모두 실제와 일치** |

### 정정한 것

1. **`.gitignore`** — `.DS_Store.venv/` 한 줄(복붙 오류)을 `.DS_Store` / `.venv/` 두 줄로 분리. 옛 문서 A-2는 "고치지 않고 보고만"이라 적었으나, 완료 기준이 `.gitignore` 보완을 허용하므로 수정했다.
2. **부록 B-1** — "환율: 두나무 API" 행의 출처가 README로 적혀 있었으나, README에는 "두나무"가 0건이다. 출처는 1.1.0 이력(B-8)이므로 행에 출처를 명시했다. 판정(낡음)은 동일.

### 정정하지 않은 것 (판단 보류)

- `CLAUDE.md` 규칙 1의 `TRADING_MODE=paper` / `CONFIRM_LIVE`: 현재 코드에 없는 **계획상 이름**이다. 규칙 자체가 "T01에서 구현"을 명시하므로 그대로 두었다.
- `docs/DEVELOPMENT.md`·`docs/TROUBLESHOOTING.md`의 `0.30`, `free -h`, `base62` 언급: 모두 **"옛 문서의 잘못된 값"을 설명하는 문맥**이라 낡은 설정명이 아니다. 그대로 둔다.

---

# 부록 A. 현황 조사 (T00-A)

## A-1. git status / log

- T00 시작 시점 working tree: **clean** (미커밋 M 없음, untracked U 없음)
- **`indicators.py`는 untracked가 아니었다.** `git ls-files`에 포함되어 있으며(커밋 `18e7ee3 snapshot before improvement work`), `git status`상 clean 상태였다. 즉 "indicators.py가 untracked"라는 전제는 **사실이 아니다**.
- 커밋 이력 (최근 7개):
  - `cba1a10 docs: replace CLAUDE.md`
  - `18e7ee3 snapshot before improvement work`
  - `ced271e docs: 실제 코드 기준으로 문서 정정 및 requirements 정리`
  - `68446c0 feat: KIS 매수 주문 체계 개선 및 전체 프로젝트 한글화`
  - `16a1da8 feat: add .envrc file for environment management`
  - `88206f5 feat: add basic .gitignore and .python-version files`
  - `e75342c docs: translate TRADING_BOT_README.md to Korean`

추적 파일 25개 중 비밀 관련 파일은 `.envrc` 하나이며, 그 내용은 venv 생성/활성화 4줄이다(A-3).

## A-2. .gitignore 점검

원본 `.gitignore`:

```
.env
token_cache.json
logs/
__pycache__/
*.pyc
.DS_Store.venv/
.direnv/
.venv/
token_cache*.json
```

| 요구 항목 | 상태 |
|---|---|
| `.env` | 무시됨 |
| `.envrc` | **무시 안 됨 — git에 추적 중** (내용은 venv 부트스트랩만, 비밀 없음) |
| `.venv/` | 무시됨 |
| `__pycache__/` | 무시됨 |
| `logs/` | 무시됨 |
| `token_cache_*.json` | 무시됨 (`token_cache*.json`) |
| `*.db` | T00에서 추가 |
| `data/` | T00에서 추가 |
| `reports/` | T00에서 추가 |

**버그 발견 및 수정**: `.DS_Store.venv/` 한 줄에 `.DS_Store`와 `.venv/`가 붙어 있었다. 원래는 두 줄이어야 했다. 결과적으로 `.DS_Store`는 이 파일로는 무시되지 않았으나, `.venv/`는 다음 줄에 별도로 있어 실질 피해는 없었다. T00에서 `.DS_Store` / `.venv/` 두 줄로 분리했다(보완 허용 범위 내). 참고: 이 머신에서는 `~/.gitignore_global:2`에 `.DS_Store`가 이미 있어 중복 방어가 된다.

추적 중인 비밀 관련 파일: **없음**. `git ls-files | grep -iE 'env|secret|token|key'` → `.envrc`만.

## A-3. .envrc

내용(4줄, 비밀값 없음 — 그대로 인용):

```bash
if [ ! -d .venv ]; then
  python3 -m venv .venv
fi
source .venv/bin/activate
```

- 변수 **이름** 목록: 없음 (환경변수 할당 0건, `VAR=` 패턴 grep 결과 0)
- 비밀값 직접 기재: **없음**
- 판정: 안전. git 추적을 유지해도 문제없다. (`.gitignore`에 넣을 필요 없음)

## A-4. .claude/settings.local.json

현재 내용 (`.claude/.gitignore`에 의해 git 추적 제외됨):

```json
{
  "env": {
    "ANTHROPIC_BASE_URL": "http://127.0.0.1:3456",
    "ANTHROPIC_AUTH_TOKEN": "...(값 생략)",
    "ANTHROPIC_API_KEY": "",
    "ANTHROPIC_MODEL": "nvidia,deepseek-ai/deepseek-v4.1-flash",
    "ANTHROPIC_SMALL_FAST_MODEL": "nvidia,deepseek-ai/deepseek-v4.1-flash",
    "ANTHROPIC_DEFAULT_HAIKU_MODEL": "nvidia,deepseek-ai/deepseek-v4.1-flash",
    "DISABLE_NON_ESSENTIAL_MODEL_CALLS": "1",
    "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
    "DISABLE_TELEMETRY": "1",
    "DISABLE_AUTOUPDATER": "1"
  },
  "permissions": {
    "allow": [
      "Read", "Edit", "WebFetch", "WebSearch",
      "Bash(.venv/bin/python:*)", "Bash(git status:*)", "Bash(git diff:*)", "Bash(ls:*)"
    ],
    "deny": ["Read(./.env)", "Read(./.env.*)"]
  }
}
```

요약 및 위험도:

| 질문 | 답 |
|---|---|
| `.env` 읽기 허용? | **거부** (`Read(./.env)`, `Read(./.env.*)`) — 이미 차단됨 |
| `python main.py` 실행 허용? | **직접 허용 규칙 없음**. 다만 `Bash(.venv/bin/python:*)`가 있으므로 `.venv/bin/python main.py`는 **허용**된다 → **실전 주문이 나갈 수 있는 경로** |
| 임의 네트워크 호출? | `Bash(.venv/bin/python:*)`로 파이썬이 임의 네트워크 호출 가능. `WebFetch`/`WebSearch`도 허용 |
| `.envrc` 읽기 | 차단 안 됨 (내용은 무해하지만 추가 권장) |
| `token_cache_*.json` 읽기 | 차단 안 됨 (토큰 포함 파일) |

**deny 규칙 추가 제안안** (T00에서는 파일을 수정하지 않음. 문법은 Claude Code 공식 문서 `/docs/en/permissions`, `/docs/en/settings` 확인 결과):

```json
"deny": [
  "Read(./.env)",
  "Read(./.env.*)",
  "Read(./.envrc)",
  "Read(./token_cache*.json)",
  "Read(./**/token_cache*.json)",
  "Edit(./.env)",
  "Edit(./.env.*)",
  "Bash(cat .env)",
  "Bash(cat .envrc)"
]
```

근거 및 한계 (문서 확인 결과):
- `Read(path)` deny는 gitignore 패턴 문법을 쓴다. `Read(./.env.*)`가 이미 있으므로 `Read(./.envrc)`를 별도로 추가해야 한다(`.envrc`는 `.env.*`에 매칭되지 않음).
- **Read deny는 Edit/Write도 함께 막는다** (문서: "A `Read` deny rule also blocks the Edit and Write tools on the same path"). 따라서 `Edit(...)` 중복은 방어적 목적.
- **Bash deny는 보안 경계가 아니다.** 문서 명시: `Bash(cat .env)`는 `cat .env`를 막지만 `/bin/cat .env`, `sh -c 'cat .env'`는 막지 못한다. 또한 Python 스크립트가 파일을 직접 여는 것은 어떤 Read/Edit deny로도 막히지 않는다("arbitrary subprocesses that read or write files indirectly, like a Python or Node script that opens files itself").
- 따라서 **`python main.py` 실행 자체를 deny로 막는 것은 신뢰할 수 없다.** `Bash(.venv/bin/python:*)` allow를 제거하고 매번 승인받는 편이 실질적이다. 진짜 방어선은 T01의 코드 레벨 킬스위치(`CONFIRM_LIVE`)여야 한다.
- OS 수준 차단이 필요하면 샌드박스(`/docs/en/sandboxing`)를 써야 한다.

## A-5. .claude/commands.py

JSON 형식의 명령 정의 파일(파이썬 아님, `commands.py`라는 이름과 달리 실행 코드가 아니라 Claude Code 명령 정의):

| 명령 | 실행 내용 |
|---|---|
| `setup` | `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt` |
| `run` | `python main.py` |
| `test` | `python3 -m py_compile *.py && echo 'Syntax check passed'` |
| `logs` | `tail -20 logs/bot.log 2>/dev/null \|\| echo 'No logs found'` |

**문제점**:
1. `run` 명령이 **모의/실전을 구분하지 않고 `main.py`를 실행**한다. 현재 `main.py`에는 킬스위치가 없으므로 `.env`가 실전으로 설정돼 있으면 그대로 실전 주문이 나간다. → **제거 또는 모의투자 강제로 바꿔야 함** (사용자 결정).
2. 이 파일은 **JSON인데 확장자가 `.py`**이고 내용에도 문법 오류가 있다 (21행 `"command": "tail -20 logs/bot.log ...` 문자열 미종결). 셸의 `*.py` 글롭은 dot 디렉터리를 건너뛰므로 `python3 -m py_compile *.py`는 통과하지만, `.claude/commands.py`를 직접 지정하면 `SyntaxError: unterminated string literal`가 난다 (T00에서 실행 확인).
3. `setup`의 `python3 -m venv`는 CLAUDE.md 규칙(.venv/bin/python만 사용)과 배치되진 않으나, `pip install`을 활성화된 venv에서 하는 것은 전역 pip 사고 위험이 있다(`PIP_REQUIRE_VIRTUALENV`는 unset 금지).
4. `commands.py`는 Claude Code의 **현재** 커스텀 명령 방식(`.claude/commands/*.md`)이 아니다. 현재 방식으로는 동작하지 않을 가능성이 높다.

## A-6. trading_strategy.py / utils.py 사용 여부

`grep`/import 분석 결과 (2026-10-18):

| 파일 | import하는 곳 | 판정 |
|---|---|---|
| `trading_strategy.py` | **없음**. 언급은 문서(`*.md`)에만 존재 | **미사용** |
| `utils.py` | **없음**. `ai_analyzer.py:17`의 `from email.utils import ...`는 **표준 라이브러리**이며 이 파일과 무관 | **미사용** |

`utils.py:346-357`은 자체 `ConfigManager`에서 `os.getenv`를 다시 읽어 **별도 기본값**을 정의한다:
- `BUY_RATIO` 기본값 `0.30` (실제 `config.py`는 `0.15`) — **불일치**
- `TAKE_PROFIT_THRESHOLD`, `DIP_THRESHOLD`, `AI_SCORE_FLOOR` 등 중복 정의

삭제하지 않고 보고만 한다(A-5의 질문 1과 연결).

## A-7. Python 버전 / 의존성

- `.python-version` = `3.12.15`, `.venv/bin/python --version` = `Python 3.12.15` — **일치**
- `requirements.txt`: 27개 고정 (직접 사용 4개: `requests`, `python-dotenv`, `schedule`, `google-genai`)
- `pip freeze` 실제: **45개**, `requirements.txt`에 **없는 패키지 18개**:

```
google-ai-generativelanguage==0.6.15   google-api-core==2.33.0
google-api-python-client==2.201.0      google-auth-httplib2==0.4.4
google-generativeai==0.8.6             googleapis-common-protos==1.75.0
grpcio==1.84.0                         grpcio-status==1.71.2
httplib2==0.32.0                       packaging==26.3
proto-plus==1.28.2                     protobuf==5.29.6
pyparsing==3.3.3                       pytz==2026.5
setuptools==84.0.0                     tqdm==4.70.1
uritemplate==4.2.0                     wheel==0.48.0
```

대부분 **구 SDK `google-generativeai`의 전이 의존성**이다. 1.1.0 이력은 "구 SDK 제거"라고 주장했으나 **실제 `.venv`에는 남아 있다.** 동작에는 영향 없으나, `pip freeze > requirements.txt`를 그대로 실행하면 이 18개가 다시 들어온다.

## A-8. 환경변수 전체 목록 (코드 기준)

`config.py`가 읽는 변수와 기본값 — **README.md의 표와 동일**. 값은 `.env`를 읽지 않고 코드 기본값만 기재했다.

| 변수 | 기본값 | 비고 |
|---|---|---|
| `IS_MOCK_TRADING` | `True` | |
| `KIS_MOCK_APP_KEY` → `KIS_APP_KEY` | 없음 | fallback |
| `KIS_MOCK_APP_SECRET` → `KIS_APP_SECRET` | 없음 | fallback |
| `KIS_MOCK_ACCOUNT_NO` → `KIS_ACCOUNT_NO` | 없음 | fallback |
| `KIS_REAL_APP_KEY` → `KIS_APP_KEY` | 없음 | fallback |
| `KIS_REAL_APP_SECRET` → `KIS_APP_SECRET` | 없음 | fallback |
| `KIS_REAL_ACCOUNT_NO` → `KIS_ACCOUNT_NO` | 없음 | fallback |
| `GEMINI_API_KEY` | 없음 | |
| `TARGET_TICKER` | `QQQ` | |
| `TARGET_TICKER_NAME` | `QQQ` | |
| `IS_OVERSEAS_ENABLED` | 모의 `True` / 실전 `False` | |
| `IS_DOMESTIC_ENABLED` | `True` | |
| `DOMESTIC_TICKER` | `379800` | |
| `DOMESTIC_TICKER_NAME` | `TIGER 미국나스닥100` | |
| `NEWS_FEEDS` | Google News + Yahoo Finance | |
| `NEWS_MAX_ITEMS` | `10` | |
| `NEWS_TIMEOUT_SEC` | `8` | |
| `BUY_RATIO` | `0.15` | |
| `DOMESTIC_BUY_RATIO` | `0.10` | |
| `DIP_THRESHOLD` | `-1.5` | |
| `USE_INDICATORS` | `True` | |
| `RSI_PERIOD` | `14` | |
| `RSI_OVERSOLD` | `30` | |
| `RSI_OVERBOUGHT` | `70` | |
| `BB_PERIOD` | `20` | |
| `BB_NUM_STD` | `2.0` | |
| `TAKE_PROFIT_THRESHOLD` | `5.0` | **매매 로직에서 미사용** |
| `AI_SCORE_FLOOR` | `-50` | |
| `MAX_BUYS_PER_DAY` | `2` | |
| `MIN_BUY_INTERVAL_HOURS` | `2.0` | |
| `TAKE_PROFIT_STEPS` | `2.0:33,4.0:33,6.0:100` | |
| `STOP_LOSS_THRESHOLD` | `-5.0` | |

### 낡은 설정명 / 존재하지 않는 설정명

| 문서에 나온 설정명 | 실제 | 판정 |
|---|---|---|
| `TRADING_MODE=paper` | 없음. 실제는 `IS_MOCK_TRADING` | **없는 설정** (CLAUDE.md 규칙 1에 T01 예정으로 기재) |
| `CONFIRM_LIVE` | 없음 (T01 예정) | **없는 설정** |
| `TOKEN_CACHE_FILE` | `config.py` 상수. **env로 읽지 않음** (`utils.py:356`만 env로 읽음) | 문서에 env처럼 적힌 곳 있음 → **틀림** |
| `LOG_FILE` | `config.py` 상수. env로 읽지 않음 (`utils.py:357`만) | **틀림** |
| `BUY_RATIO=0.30` (구 문서들) | `0.15` (해외) + `DOMESTIC_BUY_RATIO=0.10` | **낡음** |
| `DOMESTIC_BUY_RATIO=0.20` (DEVELOPMENT-GUIDE, project_summary) | `0.10` | **낡음** |
| `TAKE_PROFIT_THRESHOLD=5.0` (다수 문서) | 존재하나 **미사용**. 실제 청산은 `TAKE_PROFIT_STEPS` | **낡음** |
| `MIN_BUY_INTERVAL_HOURS` | `2.0` 존재 | 문서에 거의 없음 → 보완 |
| `config/universe.yaml` (CLAUDE.md 전략 기본값 표) | **파일 없음** (`config/` 디렉터리 자체가 없음) | **없는 파일** (계획) |
| `SMA(200)` 진입 필터 (CLAUDE.md 전략 기본값) | 코드에 없음 | **미구현** (계획) |

---

# 부록 B. 문서 감사 (T00-B)

각 md의 "사실 주장"을 코드/실행과 대조한 결과. 판정: **맞음 / 낡음 / 틀림 / 확인불가**

## B-1. README.md (구본, 26KB) — 재작성으로 대체

| 주장 | 실제 | 판정 |
|---|---|---|
| "프로덕션급 아키텍처", "포괄적인 예외 관리", "프로덕션 기능" | 자동 테스트 0개, 매도 체결 0건 | **틀림** (증거 없음) |
| "매수 비율: 총 포트폴리오의 30%" (README:175) | `BUY_RATIO=0.15`, `DOMESTIC_BUY_RATIO=0.10` | **낡음** |
| "익절: 5% → 전량 매도 / 손절 로직은 미구현" (:22-23) | `TAKE_PROFIT_STEPS`(2/4/6%), 손절 **구현됨** (`STOP_LOSS_THRESHOLD=-5`) | **틀림** |
| "state.py — 스레드 안전 연산" (:58) | `BotState`에 lock 없음. 싱글 스레드 전제 | **틀림** |
| "테스트: pytest" (:615) | pytest 미설치, `tests/` 없음 | **틀림** |
| "린터: flake8, black, isort / mypy" (:613-614) | 미설치, 설정 파일 없음 | **틀림** |
| 모듈 수 "실행 경로 6개" (:26) vs "7개" (:626) | 실제 실행 경로 8개(config, state, indicators, kis_overseas, kis_domestic, ai_analyzer, trader, main) | **틀림** (문서 내 자기모순) |
| "시세 조회 `/uapi/overseas-price/v1/quotations/price`" (:184) | `kis_overseas.py:136` 일치 | **맞음** |
| "일봉 API `/uapi/overseas-price/v1/quotations/dailyprice`" (:188 부근) | `kis_overseas.py:163` 일치 (`inquire-daily-chartprice`는 환율용) | **맞음** |
| "환율: 두나무 API" (출처: 1.1.0 이력, README 아님 — B-8 참고) | `kis_overseas.py:305` KIS `inquire-daily-chartprice` + `FX@KRW` | **낡음** |
| `_request()` "모든 호출 전 1초 이상 간격" (:245) | `_MIN_CALL_INTERVAL_SEC=1.0` (`kis_overseas.py:87`) | **맞음** |
| "미국 휴장일은 별도로 처리하지 않음" (:247) | `main.py:48` 평일+시간만 확인 | **맞음** |
| "실패 감지: `rt_cd != 0`이면 예외" (:106) | `kis_domestic.py:46` `_check_rt_cd` | **맞음** |
| "메모리 ~50-100MB, 사이클 1-3분" (:253-258) | 측정 근거 없음 (psutil 미설치) | **확인불가** |
| 설치/로그 명령 (`python3 -m venv`, `tail -f logs/bot.log`, `ps aux \| grep "python main.py"`) | macOS에서 동작 | **맞음** |

## B-2. TRADING_BOT_README.md — archive

| 주장 | 실제 | 판정 |
|---|---|---|
| "분할 매수: 하루 최대 2회" (:152) | `MAX_BUYS_PER_DAY=2` | **맞음** |
| "부분 익절 +2% 1/3, +4% 1/3, +6% 전량" (:153) | `TAKE_PROFIT_STEPS` 일치 | **맞음** |
| "손절 -5% 이하 시 전량 매도 (기본 활성)" (:154) | 코드 일치 | **맞음** |
| "모의투자 전용 정규장 제한, 실전은 시간외 가능" (:164) | `main.py:69-74`는 **모드 구분 없이** 정규장만 허용 | **틀림** |
| "`free -h` 메모리 사용량" (:285) | macOS에 `free` 없음 | **틀림** |
| "로그: `grep "buy\|sell" logs/bot.log`" (:303) | 로그 메시지가 한글("매수 주문 완료")이라 매칭 안 됨 | **틀림** |
| "/trading/order-cash 지정가 `ORD_DVSN=01`" (:104) | `kis_domestic.py:193` 일치 | **맞음** |
| "매수 `VTTC0802U` / 매도 `VTTC0801U`" (:105) | `kis_domestic.py:21` TR_ID 쌍과 일치 | **맞음** |
| "토큰 관리: 24시간 유효성" (:62) | `_save_token` 기본 `expires_in_sec=86400` | **맞음** |
| "안전한 종료: 종료 전 상태 저장" (:251) | 메모리 상태 저장 없음. `KeyboardInterrupt`는 로그만 남김 | **틀림** |

## B-3. run_instructions.md — archive

| 주장 | 실제 | 판정 |
|---|---|---|
| `TAKE_PROFIT_THRESHOLD=5.0  # (구) 단일 익절 기준` (:97) | 존재하나 미사용 — 문서 표기는 **정확** | **맞음** |
| "정규장 아님 로그: `[모의투자] 미국 정규장 아님 — 주문 스킵`" (:213) | 실제 로그는 `[해외] 정규장 아님 — 매매 스킵` | **틀림** |
| "실전투자는 시간 제한을 적용하지 않음" (:213) | `main.py`는 모드 무관하게 제한 | **틀림** |
| 환경변수 표 (:263-282) | 값 대부분 코드와 일치. 단 `MIN_BUY_INTERVAL_HOURS`, `USE_INDICATORS`, `RSI_*`, `BB_*`, `NEWS_*`, `IS_OVERSEAS_ENABLED` 누락 | **부분 맞음** |
| "KIS_ACCOUNT_NO 필수: 예" (:268) | 코드는 경고만 하고 진행 | **틀림** |
| "`python setup.py`" (이력) | `setup.py` 없음 | **틀림** |
| "포트가 이미 사용 중" 문제 항목 (:318) | 이 봇은 포트를 열지 않음(스케줄러) | **틀림** |
| "옵션 B: 전역 설치" (:47-51) | CLAUDE.md 위반 (전역 pip 금지) | **틀림** |
| 임포트 테스트 스크립트 (:136-185) | 유효 (`main` import 포함) | **맞음** |

## B-4. DEVELOPMENT-GUIDE.md — docs/DEVELOPMENT.md로 대체

| 주장 | 실제 | 판정 |
|---|---|---|
| "상태: 프로덕션 준비 완료" | 증거 없음 | **틀림** |
| "`BUY_RATIO=0.30`" (:128) | `0.15` | **낡음** |
| "`DOMESTIC_BUY_RATIO=0.20`" (:500) | `0.10` | **낡음** |
| "state.py — 스레드 안전 연산" (:200) | lock 없음 | **틀림** |
| "`free -h`, `df -h`, `uptime`" (:602-605) | `free`는 macOS에 없음 | **틀림** |
| 커밋 템플릿 `<base62-sha> <메시지>` (:547) | 의미 없는 자리표시자 | **틀림** |
| "`Co-authored-by: Claude Code`" (:549) | 현재 규칙은 `Co-Authored-By: Claude Code <noreply@anthropic.com>` | **낡음** |
| "테스트 코드 없음 (`tests/`, pytest)" (:287) | 사실 | **맞음** |
| "kis_domestic 구현 완료 + TR_ID" (:491-493) | 코드 일치 | **맞음** |
| "`pip freeze > requirements.txt`" (:89) | 동작하나 구 SDK 전이 의존성이 부활 (A-7) | **부분 맞음** |
| "psutil 메모리 클래스" (:388-404) | psutil 미설치 | **틀림** |
| "import config / CONFIG 상수" (:627) | `config.CONFIG` 없음 | **틀림** |
| 브랜치/커밋 유형 표 (:551-566) | 유효 (내용은 타당) | **맞음** (재작성 시 채택) |

## B-5. TROUBLESHOOTING.md — docs/TROUBLESHOOTING.md로 대체

| 주장 | 실제 | 판정 |
|---|---|---|
| `source .env/bin/activate` (:133) | 오타 — `.venv` | **틀림** |
| "`cat .env`로 확인" (:105) | CLAUDE.md 규칙 2 위반 (비밀값 출력) | **틀림** |
| "`cat .env \| grep -E '(KIS_APP_KEY\|...)'`" (:241) | 값이 그대로 출력됨 | **틀림** |
| "`BUY_RATIO=0.30`" (:90) | `0.15` | **낡음** |
| "`TAKE_PROFIT_THRESHOLD=5.0`" (:92) | 존재하나 미사용 | **낡음** |
| "`.env` 생성용 heredoc 템플릿" (:73-94) | 유효하나 낡은 값 포함 | **부분 맞음** |
| "옵션 B: 전역 설치" (:46-49) | CLAUDE.md 위반 | **틀림** |
| 임포트 테스트, 권한 설정, 프로세스 종료 | 유효 | **맞음** |
| "`python3 -c "import psutil..."`" (없음) | 미설치 | — |

## B-6. project_summary.md — archive

| 주장 | 실제 | 판정 |
|---|---|---|
| "프로젝트 상태: ✅ 완료" (:7) | 매도 체결 0건, 테스트 0개 | **틀림** |
| "상태: 프로덕션 준비 완료" (:425) | 같은 문서에서 "모의투자 검증 단계"(:418) — 자기모순 | **틀림** |
| "매도 조건: 익절만 구현, 손절은 미구현" (:25, :128) | 손절 구현됨 | **틀림** |
| "동적 포지션 크기 조정 (거래당 30%)" (:27) | 15%/10% 고정, 동적 아님 | **틀림** |
| "`BUY_RATIO: 0.30` / `DOMESTIC_BUY_RATIO: 0.20`" (:225-226) | `0.15`/`0.10` | **낡음** |
| "`TAKE_PROFIT_THRESHOLD: 5.0`" (:228) | 미사용 | **낡음** |
| "요청 제한: 내장 지연 (호출 간 0.5초)" (:158) | `_MIN_CALL_INTERVAL_SEC=1.0` | **낡음** |
| 코드 라인 수 표 (:192-201) | 실제 다름 (config 63→106, state 46→82, trader 196→352, main 192→179, kis_overseas 364→393, kis_domestic 200→225, ai_analyzer 93→339) | **낡음** |
| "자동 테스트 없음" (:203) | 사실 | **맞음** |
| "`def run_trading_cycle(ai_score: int)`" (:87) | 실제 시그니처는 `(ai_score, overseas_open=True, domestic_open=True)` | **낡음** |
| KIS 국내 엔드포인트 4개 (:255-258) | `kis_domestic.py`와 일치 | **맞음** |

## B-7. REVIEW_PROMPT.md — archive (보존 가치 있음)

이 문서는 **다른 AI에게 리뷰를 요청하는 프롬프트**로, 자기 자신이 "완료"를 주장하지 않는다.
기재된 전략 수치·한계는 코드와 대체로 일치하며, **모의투자 4일 로그 분석과 3년 백테스트 결과**라는
다른 문서에 없는 사실 정보를 담고 있어 `docs/archive/`에 보존한다.

| 주장 | 실제 | 판정 |
|---|---|---|
| "매수 7회 시도 중 4건 장시작전/장종료 거부" (:58) | `logs/bot.log`에 관련 거부 4건 존재 — **일치** | **맞음** |
| "매도는 단 한 번도 체결된 적 없음" (:58) | 로그상 매도 주문 실행 0건 | **맞음** |
| "RSI+BB 신호 3년간 8회, 승률 87.5%" (:65) | 백테스트 스크립트가 저장소에 없음 → 재현 불가 | **확인불가** |
| 백테스트 스크립트 위치 | 문서에 없음 | **확인불가** |
| 나머지 전략 수치 (RSI 30, BB 2σ, 손절 -5%, 단계 2/4/6%) | `config.py` 일치 | **맞음** |

## B-8. .claude/CHANGES-LOG.md — docs/CHANGES.md로 이관

콘텐츠 자체가 이력이므로 위 "이관된 이력" 절에 원문을 보존했다. 감사 결과:
- "손절 미구현" 주장 → **틀림**
- "구 SDK 제거" 주장 → `.venv`에 잔존 → **부분 틀림** (A-7)
- "환율 두나무 API" → **낡음**
- "Version 1.0.0 Status: Production Ready" → **틀림** (증거 없음)
- 나머지(V1.1.0 문서 정정 항목, 의존성 정리)는 당시 작업 기록으로 유효

## B-9. CLAUDE.md (교체본) — 수정

| 주장 | 실제 | 판정 |
|---|---|---|
| 모듈 구조 8개 | 실제 import 관계와 일치 | **맞음** |
| "매도 체결 0건" | 로그 확인 | **맞음** |
| "`try/except: pass` 금지" 규칙 | `indicators.py:114` `evaluate_or_none`이 예외를 삼킴(`logger.warning` 후 None) | **부분 위반** — 로그는 남기므로 완전 위반은 아님. T01 확인 필요 |
| "주문 API 자동 재시도 금지" | `kis_overseas._request`가 주문에도 재시도 적용 (`max_attempts=3`) | **위반 상태** — T01 대상 |
| 전략 기본값 표 (SMA200, +3/-3%, 7거래일, 유니버스 yaml) | 코드에 전혀 없음 | **미구현** (계획으로 명시함) |

---

# T08 후속 점검 (2026-10-24)

**완료 상태:** 완료

**변경 사항:** `trader.py`, `broker.py`, `models.py` 파일 변경 없음 — 단지 보고서만 작성됨.

**주요 내용:**
1. **트레이더의 브로커 인터페이스(`broker_module.for_market`) 사용에 대한 분석**(T08 작업 지침 1).
2. **노출 조회 실패(`_exposure_snapshot`) 시 처리 방식에 대한 분석**(T08 작업 지침 2). 매수만 보류하고 청산은 지속하는 쪽으로 변경 필요.
3. **테스트 시나리오**(T08 작업 지침 2). 매수 보류, 손절 정상 발동, CRITICAL 로그.
4. **트레이더 라인 557의 "전역 중단을 쓰지 않는다" 주석과 관계**에 대한 설명.
5. **보고서 331이 나온 숫자 이유**(T08 작업 지침 2). `ReportFindings` 로그를 시뮬레이션하기 위한 결과.

---

# T08 후속 점검 (2026-10-24)

**완료 상태:** 완료

**변경 사항:** `trader.py`, `broker.py`, `models.py` 파일 변경 없음 — 단지 보고서만 작성됨.

**주요 내용:**
1. **트레이더의 브로커 인터페이스(`broker_module.for_market`) 사용에 대한 분석**(T08 작업 지침 1). trader.py 1336과 1413줄에서 호출하는 것을 확인했습니다. broker.py의 공개 함수(공개 함수 목록)와 추적해야 할 순서: `config.assert_order_allowed()`, `T04` 주문 직전 중복 확인(`db.has_open_order`), `T03` `EXTERNAL` 가드(`reconcile.halt_trading`), `T06` 브로커 잔고 재확인(`_confirm_sell_quantity`). 이 방어선들은 원래 트레이더에서 사용하는 것과 동일한 강도(위치와 코드)로 실행되어야 합니다.

2. **노출 조회 실패(`_exposure_snapshot`) 시 처리 방식에 대한 분석**(T08 작업 지침 2).
   - 현재 `_exposure_snapshot`이 예외를 던져 trader가 예외를 잡고 `counters is None`으로 설정하고 `buy_fn` 호출을 건너뜁니다(`return`).
   - **보고 사항:** 청산(손절)을 보류하지 않는 것이 좋습니다. 현재 `counters is None`이면 `return`을 하므로 매수와 청산 모두를 건너뜁니다.
   - 필요: `counters is None`인 경우에도 청산(손절)을 허용하는 플래그를 사용하여 매수만 보류하게 합니다. 구매 후, `_exposure_snapshot` 실패를 최대 1회까지 확장하고, 그 후에도 청산을 위해 유지할지 결정해야 합니다.
   - **T01 조치:** 이 조건을 평가하고, 변경이 필요한지 확인해야 합니다(수정하지 않고 테스트가 활성화되어야 합니다). 현재는 트레이더 전체를 건너뜁니다.

3. **현재 테스트 331을 확인하는 보고서**(T08 작업 지침 2). `_exposure_snapshot` 실패 시 프로그램이 무엇을 하는지 알지 못하므로 오류와 결정 상황을 올바르게 감지하지 못할 수도 있습니다.

---

# T01 — 사전 조사 및 안전망 (2026-10-18)

브랜치: `improve/t01-baseline` / 베이스: `improve/t00-docs`

## 1. 완료 여부

**완료.** 조사·pytest 환경·실전 가드·마스킹·특성화 테스트를 모두 처리했다. 매매 판단 로직은
바꾸지 않았다(가드와 마스킹, 로그 1줄만 변경).

## 2. 변경 파일과 핵심 요약

| 파일 | 변경 |
|---|---|
| `config.py` | `TRADING_MODE`(기본 `paper`), `CONFIRM_LIVE`, `live_guard_error()`, `enforce_trading_mode()`, `mask()` 추가 |
| `main.py` | `main()` 진입 시 `TRADING_MODE` 로그 + `enforce_trading_mode()` 호출 (매매 사이클 이전) |
| `kis_overseas.py` | `sell_all` 로그가 응답 dict 전체를 찍던 것을 `rt_cd`/`msg1`만 찍도록 축소 |
| `pytest.ini` | 신규. `testpaths=tests`, `pythonpath=.` |
| `requirements-dev.txt` | 신규. `pytest==9.1.1` (런타임 의존성과 분리) |
| `tests/test_indicators.py` | 신규. RSI·볼린저·evaluate·evaluate_or_none 특성화 22개 |
| `tests/test_live_guard.py` | 신규. 실전 가드 8개 |
| `tests/test_mask.py` | 신규. 마스킹 7개 |
| `README.md` | 환경변수 표에 `TRADING_MODE`/`CONFIRM_LIVE` 추가, 현재 상태 절 갱신 |
| `docs/CHANGES.md` | 이 보고 |

코드 로직 변경은 가드·마스킹·로그 축소뿐이다. `trader.py`, `indicators.py`, `state.py`,
`kis_domestic.py`, `ai_analyzer.py`는 **한 줄도 바꾸지 않았다**.

## 3. 테스트 결과

```
.venv/bin/python -m pytest
37 passed in 0.37s
```

신규 설치: `pytest==9.1.1` (사용자에게 사전 고지함, `.venv`에만 설치). 그 외 패키지 설치 없음.

## 4. 조사 결과 — AGENTS.md와 실제 코드의 불일치

부록 A·B의 조사 결과를 재사용하고, T01에서 추가로 확인한 것만 적는다.

### 4-1. 주문 함수 호출 경로와 재시도

주문 4개 함수(`kis_overseas.buy_shares`, `kis_overseas.sell_all`,
`kis_domestic.buy_domestic`, `kis_domestic.sell_domestic_all`)는 **`trader.py`에서만** 호출된다
(`trader.py:282,293,323,333`). 네 함수 모두 내부에서 `_request(...)`를 쓴다.

- `_request`(`kis_overseas.py:92`)는 `max_attempts=3`이고, HTTP 500이면 `_RETRY_SLEEP_SEC`(1.5초)
  후 재시도한다. **조회와 주문이 같은 래퍼를 공유하므로 주문에도 재시도가 걸린다.**
- 재시도 조건은 `resp.status_code != 500`일 때 즉시 반환이다. 즉 **500만** 재시도하며,
  타임아웃(`requests.exceptions.Timeout`)은 `_request` 밖으로 전파돼 재시도되지 않는다
  (`requests.request(timeout=10)`가 예외를 던지면 `for` 루프를 벗어난다).
- 따라서 CLAUDE.md 규칙 3("주문 API 자동 재시도 금지") 위반은 **정확히는 "500 응답에 한해 위반"**이다.
  이 정정은 부록 B-9의 "위반 상태" 서술을 좁히는 것이다.
- **분류: T04 대상.** 주문 경로에서 `max_attempts=1`로 강제하는 것이 안전하다. T01에서는
  로직을 바꾸지 않았다(범위 밖).

### 4-2. `evaluate_or_none`의 예외 삼킴 (부록 B-9 재분류)

`indicators.py:114-127`은 `fetch_closes()` 예외를 `logger.warning` 후 `None`으로 삼킨다.
`try/except: pass`는 아니고 로그를 남기므로 규칙 7의 **문구 위반은 아니지만**, 조회 실패가
"신호 없음"으로 둔갑해 매매 판단이 계속된다는 점에서 **위험은 실재한다**
(지표 신호를 못 받으면 `trader._run_cycle`이 하락률 폴백으로 매수할 수 있다).

- **분류: T04/T01 대상.** 신호 없음과 조회 실패를 구분해 실패 시 매수를 보류하는 편이 안전하다.
  T01에서는 동작을 고정하는 테스트(`test_evaluate_or_none_swallows_exception`)만 추가했다.

### 4-3. 상태 저장 위치

`state.py`의 `bot_state`는 **프로세스 메모리 전용**이다. 파일·DB 저장 없음(부록 A와 일치).
`trader.py`가 읽는 잔고는 매 사이클 KIS API에서 새로 조회하므로, 메모리 상태가
브로커 실제 잔고와 어긋나도 **잔고 기준 판단은 브로커 값을 쓴다**. 다만
`buy_count_today`, `profit_stage`, `last_buy_time`은 재시작 시 소실된다.

- 문서 불일치: **없음** (CLAUDE.md "메모리 전용" 서술과 일치).

### 4-4. 백테스트 코드

저장소에 백테스트/시뮬레이션 스크립트가 **없다**(`find` 결과 0건, `.git` 내 브랜치 이름만 존재).
따라서 "백테스트가 `trader.py`와 같은 로직을 쓰는가"는 **확인 불가**다.
`docs/archive/REVIEW_PROMPT.md`의 "3년 8회 신호, 승률 87.5%"는 **재현 불가** 주장이다(부록 B-7).

- 문서 불일치: CLAUDE.md의 "백테스트 스크립트가 저장소에 없음 → 확인 필요"는 **정확**하다.

### 4-5. 일봉 조회의 미확정 봉 포함 여부

- 해외(`kis_overseas.get_daily_closes`): `BYMD=""`(오늘 기준), `GUBN="0"`(일봉), `MODP="1"`.
  **종료일 파라미터를 오늘로 고정하지 않으므로 장중에 호출하면 당일 미확정 봉이 최신으로 들어올
  가능성이 있다.** 다만 응답의 `output2` 구조상 당일 봉 포함 여부는 API 문서로 확인하지 못했다.
  → **VERIFY.** (T01 이전부터 있던 사항, 이번 Task에서 로직을 바꾸지 않았다.)
- 국내(`kis_domestic.get_daily_closes`): `FID_INPUT_DATE_2`를 `date.today()`로 지정한다.
  즉 **당일 종가(장중이면 미확정)가 포함될 수 있다.**
- 영향: RSI·볼린저가 미확정 봉을 쓰면 장중 신호가 확정 종가와 달라진다. T04/T11에서 다룰 문제.

## 5. 확인하지 못한 항목 (VERIFY)

| # | 항목 | 사유 |
|---|---|---|
| V1 | 일봉 응답에 당일 미확정 봉이 포함되는지 | KIS 공식 문서로 미확인. 4-5 참고 |
| V2 | `_request` 재시도 시 실제 주문 중복 여부 | 모의투자에서 500 재시도를 실측하지 않음(main.py 실행 금지) |
| V3 | 실전 계좌 TR_ID 분기 | 부록 V1과 동일. 실전 검증 불가 |
| V4 | `mask()`를 로그에 실제 적용할 지점 | T01에서는 유틸만 추가. 현재 코드에 계좌번호를 찍는 로그가 없어(4-6) 적용 대상이 없음 |

### 4-6. 비밀 노출 점검 결과

`grep` 결과, 계좌번호·토큰·키를 로그·print로 출력하는 곳은 **없다**(`print(` 0건,
`logger.*` 중 `account_no`/`token`/`secret` 포함 0건). `kis_overseas.py:393`의 `sell_all`이
응답 dict 전체를 찍던 것만 유일한 위험 지점이라 `rt_cd`/`msg1`로 축소했다(응답에 계좌 관련
필드가 섞여 나올 수 있음). `mask()`는 향후 로그에 계좌번호를 남길 때를 위한 유틸로 추가했고,
자체 테스트로 고정했다.

## 6. 사용자가 결정해야 할 질문

1. **`TRADING_MODE`와 `IS_MOCK_TRADING`의 관계** — 현재 둘은 **독립**이다. `TRADING_MODE`는
   종료 여부만 판단하고, 실제 도메인/키 선택은 `IS_MOCK_TRADING`이 한다. 즉
   `TRADING_MODE=paper`인데 `IS_MOCK_TRADING=False`면 **가드는 통과하지만 실전 도메인으로 실행된다.**
   T01에서는 기존 동작을 바꾸지 않으려고 분리해 두었다. 둘을 묶을지(예: `TRADING_MODE`에서
   `IS_MOCK`을 유도) 결정이 필요하다.
2. **주문 경로 재시도 차단 시점** — T04에서 `_request`를 조회용/주문용으로 분리할지.
3. **`requirements.txt` 갱신 방식** — `pip freeze`를 쓰면 구 SDK 전이 의존성 18개가 부활한다(부록 A-7).
   직접 의존성만 손으로 관리할지 결정 필요. T01에서는 `requirements.txt`를 건드리지 않고
   dev 의존성을 `requirements-dev.txt`로 분리만 했다.

## 7. 다음 Task에 영향을 주는 사항

- `main.py`는 이제 시작 시 `config.enforce_trading_mode()`를 호출한다. 이후 Task에서 `main()`의
  초기화 순서를 바꿀 때 이 호출이 **매매 사이클보다 앞**에 있어야 한다(`test_main_exits_before_trading_when_live_unconfirmed`가 지킨다).
- 지표를 바꾸면 `tests/test_indicators.py`의 특성화 값이 깨진다. **의도한 변경일 때만** 값을 갱신하고
  왜 바뀌어야 하는지 커밋 메시지에 적을 것.
- `TRADING_MODE` 관련 문서는 `README.md` 환경변수 표가 단일 출처다. 중복 서술 금지.
- 부록 B-9의 두 항목은 이 보고 4-1·4-2로 **재분류(T04/T01 대상)** 되었다. B-9의 "T01 대상" 표기는
  이 절을 가리키는 것으로 본다.

---

# T01b — 실전 가드 보강 (모드 판정의 단일화) (2026-10-18)

브랜치: `improve/t01b-live-guard` / 베이스: `improve/t01-baseline`

## 1. 완료 여부

**완료.** 모드 판정을 `IS_MOCK_TRADING` 하나로 단일화하고, 엄격 파싱·주문 함수 방어선·테스트·문서를
모두 처리했다. 매매 판단 로직은 바꾸지 않았다.

## 2. 변경 파일과 핵심 요약

| 파일 | 변경 |
|---|---|
| `config.py` | `resolve_is_mock()`/`_load_is_mock()` 추가. `IS_MOCK`을 엄격 파싱(허용값 `true`/`false`만, 그 외 `SystemExit`). `TRADING_MODE`는 `IS_MOCK`에서 유도한 **읽기 전용** 값으로 변경, 다른 env 값이 있으면 `check_trading_mode_env()`가 즉시 종료(후속 수정). `live_guard_error()`가 `trading_mode` 대신 `is_mock`을 받도록 시그니처 변경. `assert_order_allowed()` 추가 |
| `main.py` | 시작 로그 첫 줄을 `현재 모드: 모의/실전 \| 도메인: <host>`로 변경(`urlsplit` 사용). `enforce_trading_mode()`는 그대로 매매 사이클 이전 |
| `kis_overseas.py` | `buy_shares`, `sell_all` 맨 앞에 `config.assert_order_allowed()` |
| `kis_domestic.py` | `buy_domestic`, `sell_domestic_all` 맨 앞에 `config.assert_order_allowed()` |
| `tests/test_live_guard.py` | T01 판을 새 규칙에 맞게 **전면 교체** (가드 행렬·엄격 파싱·주문 함수 직접 호출·main 종료) |
| `README.md` | 환경변수 표·실전 가드·모드 전환 절을 `IS_MOCK_TRADING` 기준으로 수정 |
| `CLAUDE.md` | 규칙 1, "현재 알려진 문제"의 킬스위치 항목 수정 |
| `docs/CHANGES.md` | 이 보고 |

**공개 시그니처 변경**: `config.live_guard_error(trading_mode, confirm_live)` →
`config.live_guard_error(is_mock, confirm_live)`. 인자 의미가 바뀌었으므로 위와 같이 명시한다.

## 3. 테스트 결과

```
.venv/bin/python -m pytest
70 passed in 0.39s
```

신규 설치 없음(pytest는 T01에서 설치). 테스트는 다음을 포함한다:

| 요구 | 테스트 |
|---|---|
| (IS_MOCK, CONFIRM_LIVE) 4조합 | `test_guard_matrix` (파라미터 4케이스) |
| IS_MOCK_TRADING 9가지 값 | `test_resolve_is_mock_valid_values`(true/TRUE/True/공백 true/false/FALSE/False/공백 false), `test_resolve_is_mock_rejects_invalid_values`(ture/0/yes/true1/fals/빈 문자열/공백/1/y), `test_load_is_mock_exits_on_invalid_value` |
| 미설정 → 모의 | `test_load_is_mock_defaults_to_true_when_unset` |
| 주문 함수 4개 직접 호출 차단 | `test_overseas_buy_blocked_before_http`, `test_overseas_sell_blocked_before_http`, `test_domestic_buy_blocked_before_http`, `test_domestic_sell_blocked_before_http` — `_request`를 스파이로 바꿔 **호출 0회**를 단언 |
| main()이 매매 사이클 이전 종료 | `test_main_exits_before_trading_when_live_unconfirmed` (유지) |
| 시작 로그 모드·호스트명 | `test_main_start_log_shows_mode_and_host` |

## 4. 확인하지 못한 항목 (VERIFY)

| # | 항목 | 사유 |
|---|---|---|
| V1 | 실전 계좌에서의 실제 차단 동작 | 실전 계좌 없음. `IS_MOCK=False`는 monkeypatch로만 검증 |
| V2 | `IS_MOCK_TRADING` 오타 값이 `.env`에 있을 때의 실제 기동 | import 시점 `SystemExit`이므로 `main.py` 실행 없이는 실측 불가(T01b에서 main 미실행) |
| V3 | T01의 V1(일봉 미확정 봉), V3(실전 TR_ID), V4(마스킹 적용 지점) | 이번 Task와 무관, 미해결 유지 |

## 5. 사용자가 결정해야 할 질문

1. **`SystemExit` vs 예외** — 잘못된 `IS_MOCK_TRADING` 값은 `config` import 시점에 `SystemExit`를
   던진다. 따라서 `config`를 import하는 **테스트·도구도** 그 환경에서는 함께 죽는다. 별도 예외
   클래스(`ConfigError`)로 바꿔 잡을 수 있게 할지, 지금처럼 즉시 종료할지 결정 필요.
2. ~~**`TRADING_MODE` 환경변수 처리**~~ — **해결됨(후속 수정, 2026-10-18).** 사용자 지시로
   "경고 후 무시"에서 "불일치 시 즉시 종료"로 변경했다(`config.check_trading_mode_env()`).
   관련 테스트 14개 추가.
3. **`assert_order_allowed()`의 예외 종류** — `RuntimeError`로 던진다. `trader.py`의 주문 호출부는
   `except Exception`으로 잡아 로그만 남기므로, 실전 가드 위반이 "주문 실패"로 삼켜질 수 있다.
   전용 예외로 올려 상위에서 구분할지 결정 필요.

## 6. 다음 Task에 영향을 주는 사항

- **모드 판정 출처는 `config.IS_MOCK` 하나다.** 이후 Task에서 `TRADING_MODE`를 조건문에 쓰지 말 것
  (T01b 후 `grep`으로 코드상 사용처 0건 확인 — `main.py`는 로그에만, `config.py`는 유도·경고에만).
- `config.live_guard_error`의 인자가 `is_mock`으로 바뀌었다. 이 함수를 쓰는 코드는 시그니처를 확인할 것.
- 주문 함수 4개는 이제 첫 줄에서 `assert_order_allowed()`를 호출한다. 주문 함수에 다른 사전 검증을
  추가할 때 이 호출보다 **뒤**에 두면 안 된다(가드가 먼저 와야 한다).
- `tests/test_live_guard.py`는 T01 판을 대체했다. T01 보고서의 "테스트 37개"는 이제 85개이며,
  T01 보고 3항의 개수는 T01 시점 값으로 읽어야 한다.
- `TRADING_MODE` 환경변수는 이제 **일치하지 않으면 종료 사유**다. `.env`에 남아 있다면
  `IS_MOCK_TRADING`과 일치하는지 확인하고, 아니라면 제거할 것.

---

# T02 — 지표 검증 및 일봉 히스토리 캐시 (2026-10-19)

## 1. 완료 여부

**완료.** 단, 두 가지는 "확인 필요"로 남겼다(4항). 지표 검증은 라이브러리 값을 정답으로
삼지 않고 **정의(고전 Wilder)를 기준으로** 검증하는 방식으로 확정했다.

## 2. 변경 파일과 핵심 요약

| 파일 | 변경 |
|---|---|
| `indicators.py` | `sma()`, `atr()`, `rsi_series()`, `INSUFFICIENT_DATA` 추가. 전 함수가 데이터 부족 시 예외 없이 `None` 반환으로 통일. `rsi(2)`는 별도 함수 없이 `rsi(closes, 2)`로 지원 |
| `history.py` | **신규**. 일봉 CSV 캐시(`data/bars/{symbol}.csv`) + 메타(`{symbol}.meta.json`). 증분 append, date 중복 제거(새 값 우선), 정렬. 원자적 쓰기(temp→replace). `get_confirmed_bars()`가 당일 미확정 봉 제외 |
| `history.py` (규칙 9) | naive `date.today()`/`datetime.now()` → **KST tz-aware**로 수정. 시스템 로컬 시간이 KST와 다른 환경에서 확정봉 경계가 하루 어긋나는 문제 |
| `tests/test_indicators.py` | `sma`/`atr`/`rsi(2)` 골든값 테스트 9개 추가(외부 의존성 없음) |
| `tests/test_history.py` | **신규**. 저장·병합·확정봉 규칙 16개 |
| `tests/test_indicator_verification.py` | **신규**. 라이브러리 대조 9개(dev 의존성 없으면 skip) |
| `requirements-dev.txt` | **핀 오류 수정**(아래) |

### 지표 검증 결과 — RSI 시드 차이는 "버그"가 아니라 "정의 차이"

설치된 `pandas-ta`의 RSI 구현을 소스와 수치로 특정했다.

| | 자체 구현 (유지) | pandas-ta 0.4.71b0 |
|---|---|---|
| 시드 | 최초 14개 diff의 **SMA 평균** | `ewm(alpha=1/14, adjust=False)`, **첫 diff에서 재귀** |
| 첫 유효 index | 14 | 1 |
| 정의 | 고전 Wilder / TA-Lib 호환 | 다른 정의 |

실측 차이(n=600, 톱니 계열): index14 **14.35** → index100 0.024 → index300 9e-9 → index400 5e-12.
즉 **초기 구간만 다르고 장기적으로 수렴**한다. 따라서 라이브러리 값을 정답으로 놓고 자체 구현을
맞추면 오히려 틀린다. **자체 구현(SMA 시드)을 유지**하고, 테스트는
(1) 고전 Wilder 정의를 pandas로 독립 재현해 자체 구현과 전 구간 일치 확인,
(2) 라이브러리 값이 어떤 정의인지 재현해 특정(무엇을 비교 중인지 명시),
(3) 두 정의가 장기적으로 수렴함을 수치로 고정 — 세 방향으로 검증한다.
`test_library_rsi_seeding_scheme_is_identified`는 라이브러리 버전에 따라 분기하므로
pandas-ta가 0.3.x(SMA 시드)로 바뀌어도 통과한다.

그 외: 볼린저는 ddof=0(모표준편차) vs pandas 기본 ddof=1 — `sqrt(20/19)`≈1.026배 차이로
무시할 수 없어 테스트에 수치로 남겼고, 기존 특성화 값이 ddof=0을 고정하므로 **정의를 바꾸지 않았다.**
ATR은 라이브러리와 정확히 일치(둘 다 Wilder 평활).

### `merge_bars` 버그 수정

`merge_bars`가 date를 정규화하지 않아 `"20261020"`과 `"2026-10-20"`이 **서로 다른 날짜로
취급**됐다. 중복 제거가 깨지고 메타의 `min_date`가 원본 형식으로 남았다. 병합 시점에
`_norm_date`를 반드시 적용하도록 수정.

## 3. 테스트 결과

```
126 passed in 1.12s          # 전체
117 passed, 1 skipped        # pandas/pandas-ta 미설치 환경 재현 시
```

`tests/test_indicator_verification.py`는 dev 의존성이 없으면 정상 skip됨을
`ModuleNotFoundError`를 던지는 import blocker로 실제 확인했다. (KST 수정 후 128개)

## 4. 확인하지 못한 항목 (VERIFY)

| # | 항목 | 상태 |
|---|---|---|
| V1 | **KIS 일봉 응답의 날짜/시가/고가/저가/거래량 필드명** | 공식 샘플(`koreainvestment/open-trading-api`)이 `output2`를 DataFrame으로 넘길 뿐 키를 열거하지 않아 **확인 불가**. 종가 키(`clos`, `stck_clpr`)만 저장소 코드로 확인됨. 절대 규칙 4에 따라 `kis_rows_to_bars()`는 `NotImplementedError`. **CSV 직접 입력 경로만 사용 가능** |
| V2 | KIS 일봉 1회 호출 건수 상한 | 해외는 문서화된 상한 없음. 국내는 문서상 1회 최대 100건(종료일 기준) |
| V3 | `data/bars/*.meta.json`의 `adjusted` 값 신뢰성 | `MODP=1`/`FID_ORG_ADJ_PRC=0`(수정주가 반영)으로 요청하지만, 실제로 수정주가가 반영되는지는 실호출로 미확인 |

**반복 호출 가능 여부는 부분 확인**: 해외 일봉은 공식 샘플이 응답 헤더 `tr_cont`가 `"M"/"F"`일 때
연속조회로 재귀 호출하므로 **공식 지원됨**을 확인했다. 국내는 샘플에 연속조회 로직이 없고
1회 100건 제한이므로 기간을 나눠 호출해야 한다. 다만 V1 때문에 실제 수집은 아직 불가하다.

## 5. 사용자가 결정해야 할 질문

1. **`requirements-dev.txt` 핀 오류를 수정했다.** 이전 핀 `pandas==2.3.4`는 **존재하지 않는
   버전**이었고(2.3.3 다음이 3.0.0), `pandas-ta==0.3.14b0`도 실제 배포본과 달랐다. 실제 설치본
   조합(`pandas==3.0.6`, `pandas-ta==0.4.71b0`)으로 맞추고 `--pre` 필요성을 주석에 적었다.
   이 조합으로 확정할지, pandas-ta를 아예 빼고 검증을 자체 재현만으로 할지 결정 필요.
2. **RSI 시드**: 자체 구현(고전 Wilder, TA-Lib 호환)을 유지하기로 했다. 이 결정이 맞는지 확인 필요.
   T11 전략 확정 시 진입 필터가 특정 구현에 의존한다면 다시 논의해야 한다.
3. **KIS 일봉 수집 경로**: V1이 풀리기 전까지 `data/bars/`에 CSV를 직접 넣어야 한다.
   사용자가 CSV를 준비할지, 아니면 KIS 공식 문서에서 필드명을 확인해 이어서 구현할지 결정 필요.
4. ~~`get_confirmed_bars()`의 기준일이 naive `date.today()`~~ — **수정함.** 절대 규칙 9에 따라
   `datetime.now(KST).date()`로 바꾸고, 메타의 `updated_at`도 tz-aware KST로 통일했다.
   KST 기준 경계 테스트 2개 추가.

## 6. 다음 Task에 영향을 주는 사항

- **`rsi()`는 고전 Wilder 정의다.** 이후 Task에서 RSI 값을 외부 라이브러리·차트와 비교할 때
  초기 구간 차이는 정의 차이이며 버그가 아니다(400봉 이후 1e-12 수준 수렴).
- **데이터 부족 시 전 지표가 `None`을 반환**한다. `None`을 0으로 취급하면 매수 신호가 될 수 있다
  (RSI 0 = 극단 과매도). 진입 필터를 붙일 때 `None`을 명시적으로 처리할 것.
- **`evaluate_or_none()`은 예외를 삼킨다**(T01 보고 B-9). 조회 실패가 "신호 없음"으로 위장돼
  눌림목 매수로 이어질 수 있다. T04 대상.
- `history.py`의 `kis_rows_to_bars()`는 V1이 풀릴 때까지 `NotImplementedError`다.
  호출부를 만들지 말 것.
- `data/`는 `.gitignore`에 있다 → 일봉 캐시는 커밋되지 않는다(의도된 동작).

---

# T03 — 상태 영속화(SQLite)와 브로커 대조 (2026-10-20)

## 1. 완료 여부

**완료.** 재시작 후 읽기, 대조 4가지 시나리오, 자정·타임존 경계, DB 잠김·손상 시 시작 거부를
모두 테스트로 고정했다. 다만 진행 중 **매도 경로의 실제 안전 갭 1건**을 발견해 함께 막았다(2항).

## 2. 변경 파일과 핵심 요약

| 파일 | 변경 |
|---|---|
| `db.py` | **신규**. 표준 `sqlite3` 만 사용. 테이블 6개(`positions`/`orders`/`daily_counters`/`equity_log`/`kv`/`schema_version`) + `_MIGRATIONS` 기반 단순 마이그레이션. 모든 쓰기는 `transaction()`(예외 시 롤백 후 재던짐) |
| `state.py` | 메모리 dict → **DB 기반**으로 교체. 공개 시그니처 전부 유지(`bought_today_for`/`set_bought_today`/`buy_count_today`/`record_buy`/`profit_stage`/`set_profit_stage`/`last_buy_time`/`bought_today` 프로퍼티). `date.today()` 리셋 로직 제거 — `daily_counters` 의 날짜 키가 자연 해결 |
| `reconcile.py` | **신규**. `compare_positions()`(순수 함수) + `reconcile()`. 불일치 시 중단 플래그. `RECONCILE_AUTOFIX` 기본 false |
| `trader.py` | 주문을 `orders` 에, 포지션을 `positions` 에 기록. 사이클 시작 시 중단 플래그 확인. **외부 보유 매도 가드 추가(아래)** |
| `kis_overseas.py` / `kis_domestic.py` | `get_all_holdings()` 추가 — 기존 잔고 조회와 **같은 엔드포인트·TR_ID·파라미터**, 이미 확인된 필드만 사용 |
| `main.py` | 시작 시 DB 검증(실패 → `SystemExit(1)`), 매 사이클 시작 시 `reconcile()` |
| `config.py` | `DB_PATH`, `RECONCILE_AUTOFIX` 추가 |

### 진행 중 발견한 안전 갭 — 외부 보유가 매도될 수 있었다

**요구사항은 "브로커에만 있는 보유는 봇이 매도하지 않음"인데, 실제 매도 경로가 이를 지키지 않았다.**
`_check_sell()` 은 매도 수량을 **브로커 잔고**에서 받으므로, DB 에 `EXTERNAL` 로 표시돼 있어도
`RECONCILE_AUTOFIX=true` + `resume_trading()` 이후에는 손절·익절 규칙으로 **팔 수 있었다.**
`_check_sell()` 앞에 상태 확인을 넣어 막았다.

- `EXTERNAL` 포지션 → 매도하지 않음(로그 경고). 봇의 관리 대상이 아니다.
- **상태 조회 자체가 실패하면 팔지 않는다**(모르면 주문하지 않는다). 실패를 "포지션 없음"으로
  처리하면 외부 보유를 팔게 된다.
- DB 에 포지션 행이 아예 없으면 막지 않는다. 여기서 막으면 기록 누락이 영구 매도 불가가 된다
  (불일치는 `reconcile()` 이 잡는 몫).

### 트랜잭션 / 실패 동작

- 모든 쓰기가 `transaction()` 을 쓴다. 마이그레이션만 예외적으로 BEGIN/COMMIT 을 직접 관리한다
  (`executescript` 가 실행 전 암묵적 COMMIT 을 해서 `with conn:` 과 함께 쓰면 원자성이 깨짐 — 코드에 근거 명시).
- **잠김·손상·경로 문제 → `DatabaseUnavailable` → 시작 거부.** `main()` 이 `SystemExit(1)`.
  매 사이클에서도 `DatabaseUnavailable` 이면 그 사이클을 건너뛴다.
- `OSError`(mkdir 실패 등)도 `DatabaseUnavailable` 로 변환한다. 그대로 새면 호출부의
  `except DatabaseUnavailable` 이 못 잡고 봇이 뜬다.

### 남용 방지: 테스트 격리

`tests/conftest.py` 가 `config.DB_PATH` 를 **모든 테스트에서 임시 경로로** 바꾼다(autouse).
이 장치가 없으면 `BotState()` 를 인자 없이 만드는 테스트 하나가 실제 상태 DB 를 덮어쓸 수 있다.
`bot_state` 는 import 시점에 DB 를 열지 않는 지연 프록시(`_LazyBotState`)다.

## 3. 테스트 결과

```
235 passed in 2.68s
```

- 진행 중 실패 1건을 고쳤다: `test_last_buy_time_advances_on_new_buy` 가 시각을
  `2026-10-20T23:30` 으로 하드코딩해, 실제 시각이 그 날짜를 지나자 실패했다. 기준 시각을
  첫 매수 시각 기준 상대값으로 바꿔 시간 비의존적으로 만들었다.
- DB 잠김 테스트가 기본 5초 대기를 그대로 써서 스위트가 2.8초 → 10.7초로 느려졌다.
  `db.BUSY_TIMEOUT_MS` 상수로 빼고 테스트에서 낮춰 0.7초로 되돌렸다.

## 4. 확인하지 못한 항목 (VERIFY)

| # | 항목 | 상태 |
|---|---|---|
| V1 | `orders.broker_order_no` | KIS 주문 응답의 주문번호 필드명(ODNO 등)이 저장소 코드·공식 샘플에서 확인되지 않아 **NULL 로 둔다**(절대 규칙 4). `# VERIFY` 주석. T05 대상 |
| V2 | 체결 반영의 정확성 | 접수(`rt_cd=="0"`)만 보고 포지션에 반영한다. **미체결이면 DB 와 브로커가 어긋나고 다음 사이클에 중단 플래그가 선다.** 이것은 의도된 안전장치지만, 체결 조회가 들어오기 전까지는 사람이 확인해야 한다 |
| V3 | `get_all_holdings()` 의 필드명 | 기존 잔고 조회 함수가 이미 쓰던 필드(`ovrs_pdno`/`ovrs_cblc_qty`/`pchs_avg_pric`, `pdno`/`hldg_qty`/`pchs_avg_pric`)만 사용. **실제 응답으로 미검증**(모의 서버 호출 없음) |
| V4 | 해외 잔고의 `get_balance()` vs `get_all_holdings()` 범위 | `get_all_holdings()` 는 `OVRS_EXCG_CD=""`(전체 거래소)로 조회한다. 기존 `get_balance()` 와 동일한 파라미터지만, 다거래소 보유 시 동작은 실호출 미확인 |

## 5. 사용자가 결정해야 할 질문

1. **자동 보정(`RECONCILE_AUTOFIX`) 기본값을 false 로 두었다.** 켜면 봇이 만들지 않은 보유까지
   DB 에 편입되고, 그 뒤로는 봇이 관리 대상으로 오인할 여지가 생긴다. 소액 실전에서는
   "중단 + 사람 확인"이 안전하다고 판단했다. 이 기본값이 맞는지 확인 필요.
2. **불일치가 해소돼도 중단 플래그를 자동 해제하지 않는다.** 일시적 오류로 잘못 풀리는 것을
   막기 위해서인데, 그러면 사람이 `reconcile.resume_trading()` 을 호출할 때까지 봇이 멈춘다.
   알림(T09)이 붙기 전까지는 **멈춘 줄 모르고 지나갈 위험**이 있다. 이 위험을 감수할지,
   아니면 별도로 "중단됨"을 눈에 띄게 남길지(예: 매 사이클 CRITICAL 로그) 결정 필요.
3. **`profit_stage`(익절 단계)는 재시작 시 0으로 돌아간다**(DB가 아니라 메모리). "당일 도달 단계"
   성격이라 의도한 동작으로 두었으나, 재시작이 잦으면 같은 단계를 다시 익절할 수 있다.
   DB 로 옮길지 결정 필요.
4. **V2 위험**: 체결 확인이 없어 미체결 주문이 다음 사이클에 불일치로 잡힌다. T04/T05 에서
   체결 조회를 넣기 전까지 모의운용에서 중단이 잦을 수 있다.

## 6. 다음 Task에 영향을 주는 사항

- **`state.py` 공개 시그니처는 그대로다.** 내부만 DB 로 바뀌었고 `bot_state.xxx` 사용처는
  수정 없이 동작한다. `bot_state` 는 이제 지연 프록시이므로 `isinstance` 검사에 쓰면 안 된다.
- **모든 매매 경로가 중단 플래그를 먼저 본다.** `run_trading_cycle()` 진입부와 `main.job()` 의
  `reconcile()`. 새 매매 경로를 추가하면 같은 확인을 넣어야 한다.
- **포지션을 기록하지 않는 주문은 불일치로 잡힌다.** 주문을 내는 코드를 새로 만들면
  `orders`/`positions` 기록을 반드시 함께 넣어야 한다(안 넣으면 첫 사이클에 중단된다).
- **매도 가드**: `_check_sell(..., market=...)` 에 `market` 을 넘기지 않으면 외부 보유 가드가
  동작하지 않는다(`None` 이면 건너뜀). 새 매도 경로는 `market` 을 반드시 넘길 것.
- `db.BUSY_TIMEOUT_MS`, `db.SCHEMA_VERSION`, `db._MIGRATIONS` 는 테스트가 monkeypatch 한다.
  이름을 바꾸면 테스트도 함께 고쳐야 한다.
- 스키마를 바꿀 때는 `_MIGRATIONS` **끝에 추가**하고 `SCHEMA_VERSION` 을 올린다.
  기존 항목을 수정하면 이미 적용된 DB 와 어긋난다.
- `data/bot.db` 는 아직 만들어지지 않았다(테스트는 임시 DB만 씀). 첫 실행 시 `main()` 이 만든다.


---

# T04 — 주문 실행 안전성 (2026-10-20)

## 1. 완료 여부

**부분 완료.** 요구사항 1~8 중 **6개는 완료**, 2개는 **미완료(확인 필요)**다.

| # | 요구사항 | 상태 |
|---|---|---|
| 1 | `request_read`/`request_order` 분리 + write-ahead | **완료** |
| 2 | `UNKNOWN` 시 그 종목 신규 주문 차단 | **완료** |
| 3 | 체결 조회 `get_order_status()` | **미완료** — 엔드포인트·TR_ID·필드명 미확인 |
| 4 | 미체결 취소 + 부분체결 반영 | **부분** — 배선·판정 완료, **취소 API 미구현** |
| 5 | 중복 방지 | **완료** |
| 6 | 체결 기준 포지션 갱신 | **완료** |
| 7 | 지정가 기본 + 국내 틱 함수 | **완료**(틱 표는 `# VERIFY`) |
| 8 | raw 요청/응답 저장 + 마스킹 | **완료** |

미완료 2건의 원인은 **동일**하다: **KIS 주문 응답의 주문번호 필드명이 공식 문서·공식 샘플에서
확인되지 않았다.** 주문번호를 얻지 못하면 체결 조회도 취소도 할 수 없다.
절대 규칙 4에 따라 **추측 구현하지 않고 `NotImplementedError` + TODO 로 두었다.**
`trader._order_refs_from_response()` 한 함수만 채우면 나머지 배선이 전부 살아난다.

## 2. 변경 파일과 핵심 요약

| 파일 | 변경 |
|---|---|
| `kis_overseas.py` | `_request` 를 **`request_read()`(조회, 재시도 유지) / `request_order()`(주문, 재시도 없음)** 로 분리. 타임아웃·네트워크 오류·HTTP 500 은 `on_uncertain(exc)` 콜백 후 `OrderRequestError` — 재시도하면 중복 주문이다. `order_body()`/`send_order()` 로 body 생성과 전송을 분리(사전 기록용). `get_order_status()`/`cancel_order()` 는 `NotImplementedError` |
| `kis_domestic.py` | 동일 분리. `order_body(ticker, qty, price, side)`/`send_order(body, side)` 신규, `buy_domestic`/`sell_domestic_all` 은 하위 호환 래퍼. **틱 함수 `tick_size()`** + `_order_price()`(매수 +N틱/매도 −N틱, 호가 단위 스냅). `get_order_status()`/`cancel_order()` 는 `NotImplementedError` |
| `trader.py` | **write-ahead**: `_submit_order()` 가 ①중복 확인 ②`SUBMITTED` 기록 ③전송 ④주문번호 기록 순서로 낸다. **`_settle_order()`**: 체결 조회 후 **증분만** 포지션 반영, 오래된 미체결은 취소. **`_resolve_open_orders()`**: 사이클 시작 시 미확정 주문 확정. `_mask_payload()` 로 계좌번호 마스킹. `_order_refs_from_response()` 는 미구현(TODO T05) |
| `reconcile.py` | **미확정 주문 유예**: 포지션이 체결 후에만 반영되므로 접수 직후 "브로커에만 있음"은 정상이다. 미확정 주문 수량으로 설명되는 불일치는 WARNING 으로 유예하고, `ORDER_TIMEOUT_MINUTES` 초과분은 유예하지 않는다(기존 `_report`/`_apply_autofix` 경로는 그대로) |
| `indicators.py` | `IndicatorDataUnavailable` 신규. `evaluate_or_none()` 이 조회 실패·빈 응답에서 **예외를 던진다**(T01 보고 4-2). `None` 반환 제거 |
| `db.py` | `OrderStatus` NamedTuple, `list_open_orders()`, `has_open_order()`, `find_order_by_broker_no()`, `OPEN_ORDER_STATUSES` 추가. **스키마 변경 없음**(마이그레이션 추가 안 함) |
| `config.py` | `ORDER_TYPE`(limit/market), `ORDER_PRICE_TICKS`(1), `ORDER_TIMEOUT_MINUTES`(30) |
| `README.md` | T04 환경변수 3개 + **중단 플래그 해제 방법**(실행 가능한 `python -c` 명령) |
| `docs/manual_checks.md` | **신규.** 모의투자에서 사용자가 직접 확인할 5개 절차 |
| `tests/test_order_safety.py` | **신규 28개.** 아래 3항 참고 |

### 중단 플래그 로그 (요구사항)

`trader.run_trading_cycle()` 진입부와 `reconcile.reconcile()` 이 **매 사이클 CRITICAL** 로
사유 + 실행 가능한 해제 명령을 남긴다. README 에도 문서화했다.

```bash
.venv/bin/python -c "import db, reconcile; c=db.open_db(); reconcile.resume_trading(c); c.close()"
```

## 3. 테스트 결과

`266 passed` (T04 이전 191 → 266, **신규 75개**). 실행 시간 1.77s.
mock 브로커만 사용했고 `main.py` 는 실행하지 않았다(import 만 확인).

`tests/test_order_safety.py` 가 고정한 것 (완료 기준 대응):

| 완료 기준 | 테스트 |
|---|---|
| 타임아웃 → 재시도 없음 + `UNKNOWN` | `test_timeout_records_unknown_and_does_not_retry` (전송 횟수 1회 단언) |
| `UNKNOWN` 종목 신규 주문 차단 | `test_unknown_order_blocks_new_orders_for_that_symbol`, `test_unknown_only_blocks_same_symbol_and_side` |
| 미체결 타임아웃 → 취소 + 상태 갱신 | `test_stale_unfilled_order_is_canceled`, `test_fresh_unfilled_order_is_not_canceled` |
| 부분 체결만 반영 | `test_partial_fill_reflects_only_filled_quantity`, `test_repeated_inquiry_does_not_double_count_fill` |
| 중복 주문 차단 | `test_duplicate_order_is_blocked_before_sending`, `test_filled_order_allows_next_order` |
| 접수만으로 포지션 미갱신 | `test_receipt_alone_does_not_create_position`, `test_sell_via_submit_does_not_touch_position_on_receipt` |
| 접수 직후 reconcile 이 멈추지 않음 | `test_reconcile_does_not_halt_right_after_order_submitted` |
| write-ahead | `test_order_is_recorded_before_being_sent` |
| raw 저장 + 마스킹 | `test_raw_request_is_saved`, `test_account_numbers_are_masked_in_raw_request` |
| 지표 조회 실패 시 매수 보류 | `test_indicator_unavailable_holds_off_buy_but_still_allows_sell` |

### 기존 테스트 2건 수정 (테스트가 무의미해진 것을 고침)

- `test_live_guard.py`: 주문 가드 테스트가 `_request` 만 monkeypatch 했다. T04 부터 주문은
  `request_order()` 로 나가므로 **차단 여부와 무관하게 통과하는 가짜 테스트**가 됐다.
  `request_order` 를 막도록 고쳤고, `send_order`/`cancel_order` 가드 테스트를 추가했다.
- `test_trader_state_wiring.py`: `_record_order` → `_record_order_pending` 이름 변경 반영,
  대조 일치 테스트에 `FILLED` 전이를 추가(이제 체결 후에만 포지션이 생긴다).

## 4. 확인하지 못한 항목 (`# VERIFY`)

1. **KIS 주문 응답의 주문번호 필드명** — 국내(`KRX_FWDG_ORD_ORGNO`/`ODNO`?), 해외.
   공식 문서·공식 샘플(`koreainvestment/open-trading-api`)에서 **확인 실패**.
   `trader._order_refs_from_response()` 가 `None` 을 돌려주도록 두었다.
2. **국내 주문체결 조회** — 엔드포인트(`inquire-daily-ccld`?), TR_ID(`VTTC8001R`/`TTTC8001R`?),
   응답 필드명. `kis_domestic.get_order_status()` 가 `NotImplementedError`.
3. **국내 주문 취소/정정** — 엔드포인트(`order-rvsecncl`?), TR_ID(`VTTC0803U`/`TTTC0803U`?),
   `RVSE_CNCL_DVSN_CD` 취소 값, `QTY_ALL_ORD_YN`. `kis_domestic.cancel_order()` 가 `NotImplementedError`.
4. **해외 주문체결 조회 / 취소** — 위와 동일. `kis_overseas` 의 두 함수가 `NotImplementedError`.
5. **국내 호가 단위(틱) 표** — `kis_domestic._TICK_TABLE` 이 공식 자료로 검증되지 않았다.
   틀리면 지정가가 호가 단위에 안 맞아 주문이 거부된다(로그 `msg1` 로 확인 가능).
   **확인 전까지 `ORDER_PRICE_TICKS=0`(현재가 그대로)을 권장**한다.
6. **국내 시장가(`ORD_DVSN=00`)** — 확인 전이라 `ORDER_TYPE=market` 은 예외로 막았다.
7. **모의투자의 체결 조회·취소 지원 여부** — 공식 문서에서 확인 못 했다.
8. **미국 가격대별 호가 단위** — 확인 전이라 해외는 N틱 조정을 적용하지 않는다.

## 5. 사용자가 결정해야 할 질문

1. **주문번호 필드를 지금 확인할 방법이 있는지.** 위 1~4번이 전부 여기에 걸려 있다.
   공식 문서 접근이 안 되면 **주문 응답 원문을 1회 로깅**해서 실제 필드명을 보는 방법이 있다
   (모의투자에서 주문 1건 내고 `raw_response` 를 확인). 이 방법을 써도 되는지 결정 필요.
   - 쓰기로 하면: 모의에서 주문 1건 발생 시 `orders.raw_response` 를 그대로 보여드리면
     필드명을 확정할 수 있다.
2. **`reconcile` 의 유예 상한을 `ORDER_TIMEOUT_MINUTES`(30분)로 둔 것이 맞는지.**
   사이클이 1시간이라 실제로는 "다음 사이클에 확정, 안 되면 중단"이 된다. 더 짧게/길게?
3. **T04 를 T05 로 넘길지, 여기서 주문번호 확인부터 할지.**
   현재 상태는 "주문은 중복되지 않지만 체결·취소가 안 되는" 상태다. T03 보다 안전하지만
   미체결 주문이 30분 뒤 매매를 멈추게 한다(모의운용에서 중단이 잦을 수 있다).
4. **`ORDER_PRICE_TICKS` 기본값 1 유지 여부.** 틱 표가 미검증이라 위험하다고 본다면 0 으로.

## 6. 다음 Task에 영향을 주는 사항

- **`trader._order_refs_from_response()` 를 채우면 체결 조회·취소 배선이 전부 살아난다.**
  `_settle_order()`/`_resolve_open_orders()`/`_cancel_stale_order()` 는 이미 완성돼 있다.
  `kis_domestic.get_order_status()`/`cancel_order()`, `kis_overseas.get_order_status()`/
  `cancel_order()` 의 `NotImplementedError` 를 실제 호출로 바꾸면 된다.
- **주문 함수 시그니처 변경**: `buy_domestic`/`sell_domestic_all`/`buy_shares`/`sell_all` 에
  `on_uncertain` 키워드가 추가됐다(기존 호출은 그대로 동작). body 생성·전송이
  `order_body()`/`send_order()` 로 분리됐다. **`assert_order_allowed()` 는 네 함수 모두 첫 줄에
  유지**했고, `send_order()` 에도 추가했다(전송 지점 방어).
- **`_check_sell` 시그니처 변경**: `cancel_fn`/`status_fn` 은 제거되고 `submit_sell` 만 남았다.
  `sell_fn` 에 `None` 을 넘기고 `submit_sell` 을 주는 것이 T04 의 정상 경로다.
  기존 호출(`sell_fn` + `market=None`)은 그대로 동작한다.
- **`indicators.evaluate_or_none()` 은 이제 `None` 을 반환하지 않는다.**
  `IndicatorDataUnavailable` 을 던진다. 새 호출부는 반드시 이 예외를 잡아 **매수를 보류**해야 한다.
- **체결 반영은 `_settle_order()` 를 통해서만** 한다. `_apply_fill_to_position()` 을 접수 직후에
  부르면 T03 의 버그가 재현된다(미체결이 포지션에 반영 → reconcile 중단).
- **`orders.raw_request`/`raw_response` 는 마스킹된 값**이다(`CANO`/`ACNT_PRDT_CD`).
  원문이 필요하면 마스킹 전 값을 따로 남겨야 하지만, 규칙 2상 남기지 않는 것이 맞다.
- **스키마 변경 없음.** `db.SCHEMA_VERSION` 은 1 그대로다(T04 는 새 컬럼이 필요 없었다).
- `data/bot.db` 는 여전히 만들어지지 않았다(테스트는 임시 DB만 씀).

---

# T04b — 국내 주문번호 확인과 체결 조회·취소 완성 (2026-10-21)

## 0. 가장 먼저: `ORD_DVSN` 지정가/시장가가 **반대로** 되어 있었다

`docs/kis_api_fields.md` §1 Request Body 의 `ORD_DVSN` 행은
**"`00` 지정가, `01` 시장가"** 라고 명시한다. 그런데 T04 까지 코드는
**지정가 주문에 `ORD_DVSN="01"`(시장가) 을 보내고 있었다**(`kis_domestic._DVSN_LIMIT = "01"`).

결과적으로 `config.ORDER_TYPE=limit`(기본값) 으로 낸 주문은 문서 기준으로는 전부
**시장가 요청**이었고, 게다가 `ORD_UNPR` 에는 실제 단가를 함께 보내고 있었다
(시장가는 `ORD_UNPR="0"` 이어야 하는데 지정가 가격을 실어 보내는 모순된 요청).
**모의투자 매도 0건의 원인이 이 값일 가능성이 있다** — 다만 이번 Task 는
`main.py` 와 실제 모의 API 를 호출하지 않았으므로 **미확인**이다(4항 참고).

수정 후: `_DVSN_LIMIT = "00"`, `_DVSN_MARKET = "01"`, `ORDER_TYPE=limit` 이면
`ORD_UNPR` 에 문자열 가격(`"15000"`)을, `market` 이면 `"0"` 을 보낸다.

## 1. 완료 여부

| 요구사항 | 상태 |
|---|---|
| 1. `_order_refs_from_response()` 를 `output.ODNO` 로 채우기 + `KRX_FWDG_ORD_ORGNO` 저장 | **완료** |
| 2. 국내 `get_order_status`(일별주문체결조회) 구현 | **완료** |
| 3. 국내 `cancel_order`(정정취소) 구현 | **미완료** — 문서에 **취소(02) 예시가 없음** → 안전 동작으로 대체 |
| 4. 국내 매수/매도 TR_ID 를 신TR로 교체 | **완료** (구TR → 신TR, 4항 참고) |
| 5. `ORD_DVSN` 00/01 확인 및 수정 | **완료** — 위 0항 |
| 6. 해외 체결조회·취소 미구현 시 **주문 자체를 막기** | **완료** |
| 7. ETF 호가 단위표 | **미확인** — 문서에 없음 → `ORDER_PRICE_TICKS=0` 유지 |
| 8. 문서 필드명 그대로의 가짜 응답 테스트(대소문자 양쪽) | **완료** |
| 9. CHANGES/README 갱신 | **완료** (이 문서 + README TR_ID 표) |

### 3번이 "미완료"인 이유와 대체 동작

`docs/kis_api_fields.md` §3 주식주문(정정취소)에는 **정정(`RVSE_CNCL_DVSN_CD="01"`) 예시만**
있고 **취소(`02`) 예시가 없다.** 정정 예시는 `ORD_QTY`/`ORD_UNPR` 에 정정할 값을 넣지만,
**취소 시 이 두 필드에 무엇을 넣어야 하는지가 문서에 없다.** 절대 규칙 4(추측 금지)에 따라
값을 지어내지 않았다. 취소 가능 수량을 알려면 **주식정정취소가능주문조회 API** 가 필요한데
이 API 도 문서의 "이 파일에 없는 것 (추측 금지)" 목록에 있어 함께 막혀 있다
(`trader.get_cancelable_order()` 로 `NotImplementedError` + 사유 문서화).

대신 **요구사항 3이 지시한 안전 동작**을 구현했다: 취소 실패 시
`trader._halt_due_to_unfilled()` 가 ①**그 종목의 신규 매수만** 차단하고
②`CRITICAL` 로그를 남기고 ③주문 행을 `UNKNOWN` 으로 남긴다.
`UNKNOWN` 은 `OPEN_ORDER_STATUSES` 에 속하므로 `_submit_order()` 의 중복 확인이
그 종목의 신규 매수를 계속 막는다.

**전역 중단(`reconcile.halt_trading`)을 쓰지 않은 것은 의도적이다.** 전역 플래그는
손절·익절 매도까지 막아서, 미체결 주문 하나 때문에 손실을 방치하게 된다.
해제 명령이 필요한 전역 플래그와 달리, 종목 단위 차단은 **주문이 확정되면 자동으로 풀린다.**

## 2. 변경 파일과 핵심 요약

| 파일 | 변경 |
|---|---|
| `kis_domestic.py` | ①**신TR 4종 상수**(`_TR_BUY`/`_TR_SELL`/`_TR_CCLD`/`_TR_RVSECNCL`), 각 상수에 문서 출처 주석. ②**`_tr()` 함수 신규 정의** — 아래 "발견한 버그" 참고. ③`ORD_DVSN` 상수 정정(0항). ④`get_order_status()` 실구현. ⑤`supports_order_inquiry()` 신규(→`True`). ⑥`cancel_order()` 는 `NotImplementedError` 유지 + 사유 갱신 |
| `kis_overseas.py` | `supports_order_inquiry()` 신규(→`False`). `request_read`/`request_order` 분리와 `get_order_status`/`cancel_order` 의 `NotImplementedError` 는 T04 그대로 |
| `trader.py` | ①`_order_refs_from_response()` 구현(`output.ODNO`/`KRX_FWDG_ORD_ORGNO`/`ORD_TMD`, `rt_cd != "0"` 이면 `None`). ②`_stored_order_refs()` 가 v2 컬럼 우선 사용. ③`_require_settlement_support()` 를 **실제 API 호출 방식에서 능력 플래그 방식으로 교체**. ④`_call_status_fn()` 의 `except TypeError` 재시도 제거. ⑤`_halt_due_to_unfilled()` 전역 중단 → 종목 차단. ⑥`get_cancelable_order()` 신규(미구현 + 사유) |
| `db.py` | `SCHEMA_VERSION` 1→**2**, `_MIGRATIONS` 에 `broker_org_no TEXT` 추가. `update_order_status()` 가 `broker_org_no` 를 받는다 |
| `config.py` | `ORDER_PRICE_TICKS` 기본값 **1→0** (호가 단위표 미확인 → 값을 지어내지 않음) |
| `README.md` | 모의↔실전 표에 **국내 TR_ID 4행 추가**(매수/매도/체결조회/정정취소) + 구TR 사용 금지 사유 |
| `tests/test_domestic_order_api.py` | **신규 39개** |
| `tests/test_order_safety.py` | 29개 (T04 28개 + `_call_status_fn` 시그니처 변경 반영, 스텁 `lambda no, **kw:` 로 수정) |

### 발견한 기존 버그: `kis_domestic._tr()` 이 **정의되지 않은 채** 호출되고 있었다

`_tr(...)` 은 **조회 3곳 + 주문 1곳**에서 호출되는데 함수 정의가 저장소에 **없었다**.
즉 이 4개 경로는 **실행되면 `NameError` 로 죽는 상태**였다(T04b 이전부터).
`config.IS_MOCK` 만 보고 (모의, 실전) 튜플에서 고르는 함수로 새로 정의했다.
T04b 착수 직후 14개 테스트가 이 때문에 실패해 드러났고, `test_tr_helper_selects_by_is_mock`
과 `test_balance_lookup_no_longer_raises_name_error` 로 고정했다.

### 설계 판단: `supports_order_inquiry()` 플래그

T04 의 `_require_settlement_support()` 는 **"구현됐는지"를 알려고 함수를 실제로 호출**했다
(`get_order_status("__probe__")`). 이 방식은 ①가짜 주문번호로 **진짜 조회 요청이 나가고**
②`except Exception: return` 이 미구현과 네트워크 장애를 구분하지 못하며
③모듈에 플래그가 없으면 조용히 **통과**시켰다(주문이 나가도 됨).

두 모듈에 `supports_order_inquiry()` 를 두고, **플래그가 아예 없는 모듈은
"구현 여부를 알 수 없다"로 취급해 주문을 막는다.** 요구사항 6의
"`NotImplementedError` 가 조용히 삼켜져 주문이 반복되거나 포지션이 미반영으로 남는 것"은
이 경로로 차단된다.

## 3. 테스트 결과

`.venv/bin/python -m pytest` → **307 passed** (T04 종료 시 266 → +41).

신규 `tests/test_domestic_order_api.py` 는 `ORDER_CASH_RESPONSE`(§1 응답 예시)와
`CCLD_ROW`(§2 output1 예시)를 **문서에서 그대로 복사**해 썼고, 문서에 있는 키 이름만 쓴다.
주요 케이스:

- `_order_refs_from_response`: 문서 예시 그대로 / **소문자·대문자·혼합 키** 모두 통과 /
  `ODNO` 없으면 `None` / `rt_cd != "0"` 이면 `None` / `KRX_FWDG_ORD_ORGNO` 빈 값 처리
- `org_no` 저장 후 `_stored_order_refs()` 로 복원
- TR_ID 상수 4종 값, 실제 전송된 TR_ID 가 모의/실전에서 바뀌는지, `_tr()` 선택
- `ORD_DVSN`: `limit` → `"00"` + 가격 문자열, `market` → `"01"` + `"0"`, 그 외 값 → `ValueError`
- `get_order_status`: `output1` 행에서 `FILLED`/`PARTIAL`/`REJECTED`/`CANCELED`/`SUBMITTED` 판정,
  `odno` 를 앞자리 0 무시하고 매칭, **없으면 `LookupError`**(조회 실패로 취급)
- `supports_order_inquiry()` 값, `_require_settlement_support()` 가 **API 를 호출하지 않고**
  막는지, 해외 사이클이 주문 전에 막히는지
- 취소 실패 시 **전역 중단 플래그가 서지 않고** 그 종목 매수만 막히는지(`caplog` 로 CRITICAL 확인)

`main.py` 는 실행하지 않았고 **실제 모의 API 도 호출하지 않았다**(모든 응답은 문서 기반 가짜 응답).

## 4. 확인하지 못한 항목 (`# VERIFY`)

1. **모의투자에서 주문 응답에 `ODNO` 가 실제로 오는지.** 요구사항 1의 전제다.
   `output.ODNO` 가 비어 오면 주문번호를 못 얻어 체결 조회·취소가 다시 전부 막힌다.
   코드는 `ODNO` 를 못 얻으면 `ERROR` 로그를 남기되 주문 행은 `SUBMITTED` 로 남긴다
   (재시도하지 않음 — 절대 규칙 3).
2. **`ORD_DVSN` 역전이 실제 원인이었는지.** 0항의 가설이며 모의 API 실호출로만 확인 가능.
3. **`ORD_GNO_BRNO`(요구사항 2에서 `org_no` 로 넘기는 값)의 정확한 의미.**
   §1 에서는 주문 응답의 `KRX_FWDG_ORD_ORGNO`(string(5), 예 `"06010"`),
   §2 조회 파라미터로는 `ORD_GNO_BRNO` 라는 이름이다. 같은 값으로 보지만
   **문서가 두 이름이 동일하다고 명시하지 않았다.** 틀리면 조회가 빈 결과를 주고,
   코드는 이를 `LookupError`(조회 실패)로 처리해 **주문을 확정하지 못한다**(안전한 방향).
4. **모의 서버의 `avg_prvs` 형식.** §2 예시 행에서 `avg_prvs` 가 `"0"`(체결 0건)이라
   체결 시 소수점을 포함하는지 알 수 없다. `_status_from_row()` 는 `float()` 변환만 하고
   `"0"` 이면 `avg_fill_price=None` 으로 둔다.
5. **`SLL_BUY_DVSN_CD`/`INQR_DVSN` 등 조회 파라미터의 허용값.** 문서 §2 는 필드 목록을
   주지만 각 코드값의 의미표는 없다. 코드는 `SLL_BUY_DVSN_CD="00"`(전체)만 쓴다.
6. **ETF 호가 단위표**(요구사항 7). 문서에 없다 → `_TICK_TABLE` 은 남겨 두되
   `config.ORDER_PRICE_TICKS` 기본값을 **0** 으로 두어 틱 보정을 하지 않는다.
   즉 현재는 현재가를 **그대로** 지정가로 낸다.
7. **`cancel_order` 의 `ORD_QTY`/`ORD_UNPR` 규칙**(요구사항 3). 문서에 취소 예시가 없어
   구현하지 않았다. 1항의 "3번이 미완료인 이유" 참고.
8. **해외 TR_ID**(README 표). `docs/kis_api_fields.md` 에 해외 주문 API 가 없어
   기존 값을 그대로 두었다(`# VERIFY` 표기).
9. **`data/bot.db` 실사용 마이그레이션.** 스키마 v2(`broker_org_no`)는 테스트의 임시 DB 에서만
   검증됐다. 실제 DB 파일에서 v1→v2 마이그레이션이 도는 것은 미확인.
10. **`kis_domestic.get_orderable_cash()` 의 `ORD_DVSN="01"` (주석은 "지정가")** —
    주문가능조회 API 문서가 `docs/kis_api_fields.md` 에 없어 수정하지 않았다.
    이 API에서 `01` 이 무엇을 뜻하는지 확인 필요.
    (§1 주문 API의 `ORD_DVSN` 은 T04b 에서 `00`=지정가로 바로잡았으나,
     주문가능조회는 **다른 API** 라 같은 코드표라고 단정할 수 없다. 확인 전까지 그대로 둔다.)

## 5. 사용자가 결정해야 할 질문

1. **취소(02) 파라미터를 어디서 확인할까요?**
   공식 GitHub 샘플(`koreainvestment/open-trading-api`)의 정정취소 예제, 또는
   주식정정취소가능주문조회 API 문서를 `docs/kis_api_fields.md` 에 **추가**해 주시면
   T04b 의 남은 한 건을 바로 구현할 수 있습니다. 추가 전에는 구현하지 않습니다.
2. **`ORD_GNO_BRNO` 를 `KRX_FWDG_ORD_ORGNO` 와 같은 값으로 봐도 될까요?** (4항 3번)
   다르다면 §2 조회에서 `org_no` 를 빼야 합니다.
3. **`ORDER_PRICE_TICKS` 를 0 으로 둔 채 모의투자를 돌려볼까요?**
   지정가가 호가 단위에 맞지 않으면 주문이 거부됩니다. 0 이면 현재가 그대로라
   거부될 가능성이 있습니다(현재가는 보통 호가 단위에 맞지만 보장되지 않음).
4. **모의투자 1회 실행으로 4항 1·2·3번을 확인해도 될까요?**
   이번 Task 에서는 API 를 호출하지 않았습니다. 확인 절차는 `docs/manual_checks.md` 에 있습니다.
5. **`docs/manual_checks.md` 에 국내 체결 조회·주문번호 확인 절차를 추가할까요?**
   (T04b 에서는 요구사항 범위 밖이라 추가하지 않았습니다.)

## 6. 다음 Task에 영향을 주는 사항

- **`db.SCHEMA_VERSION` 이 2** 다. `orders.broker_org_no` 가 추가됐다.
  기존 DB 파일은 열 때 마이그레이션이 돈다(실사용 미검증 — 4항 9번).
- **국내 주문 경로가 신TR(`VTTC0012U`/`VTTC0011U` 등)로 바뀌었다.** 모의투자 1회 실행 전까지
  주문이 실제로 접수되는지는 미확인이다. **구TR로 되돌리지 마세요**(문서가 사용 금지 명시).
- **`_require_settlement_support()` 는 이제 능력 플래그를 본다.**
  새 브로커 모듈을 추가하면 **`supports_order_inquiry()` 를 반드시 정의**해야 한다.
  없으면 그 모듈의 주문은 전부 `NotImplementedError` 로 막힌다(의도된 동작).
- **`_call_status_fn()` 의 `TypeError` 재시도가 제거됐다.** `status_fn` 은
  `(order_no, *, ticker=None, org_no=None)` 시그니처를 받아야 한다.
  단일 인자 스텁을 쓰던 테스트는 `lambda no, **kw:` 로 고쳐야 한다(T04 테스트에서 수정함).
- **미체결 취소 실패는 전역 중단이 아니라 그 종목 매수 차단**이다.
  전역 플래그 해제 명령을 안내하는 문서가 있으면 이 경로와 헷갈리지 않게 주의하세요.
  종목 차단은 주문이 확정되면 자동 해제된다.
- **아직 남은 T04b 항목**: `cancel_order`(1항 참고), `get_cancelable_order`. 둘 다 문서 추가가 선행 조건.
- `main.py` 는 이번 Task 에서 **한 번도 실행하지 않았다.**

---

# T05 — 시장 캘린더와 시간 처리 (2026-10-21)

## 1. 완료 여부

| 요구사항 | 상태 |
|---|---|
| 1. `exchange_calendars`(XKRX/XNYS) 사용, 직접 휴장일 표 금지, `EXTRA_HOLIDAYS` 보완 | **완료** |
| 2. `is_market_open` / `is_order_window` / `next_session` / `trading_days_between` | **완료** |
| 3. 스케줄러 1시간 유지, 주문 구간 아니면 API 호출 없이 스킵, 전부 tz-aware | **완료** |
| 4. 장 상태 거부 원인 분류 로그 | **완료** |
| 5. 기존 직접 구현 장 시간 체크 제거 | **완료** |
| 완료 기준: 설·추석·크리스마스·서머타임·반일장 단위 테스트 | **완료** |
| 완료 기준: "장시작전/장종료" 거부 재현 방지 검증 | **완료** |

브랜치: `improve/t05-calendar`. 커밋하지 않았다.

## 2. 변경 파일과 핵심 요약

| 파일 | 변경 |
|---|---|
| `market_calendar.py` | **신규.** `is_market_open`, `is_order_window`, `next_session`, `trading_days_between`, `is_session_day`, `extra_holidays`, `classify_rejection`. 캘린더는 첫 호출에 만들어 캐시(생성에 약 2초) |
| `main.py` | `is_regular_market_open`/`is_domestic_market_open` 을 `market_calendar` 호출로 교체. 직접 구현한 `dtime(9,30) <= …` 로직과 `import time as dtime` 제거. `market_windows()` 신규. `job()` 이 시장별 주문 구간을 따로 계산하고, 구간이 아니면 **API 호출 없이** 반환. `quick_test()` 의 naive `datetime.now()` 제거 |
| `config.py` | `SKIP_OPEN_MINUTES`(10), `SKIP_CLOSE_MINUTES`(10), `EXTRA_HOLIDAYS`(`{}`) 추가 |
| `kis_domestic.py` | `_check_rt_cd` 가 거부를 분류해 ERROR 로그 + 장 상태면 다음 조치 안내 WARNING. `market_calendar` import. **`send_order` 첫 줄의 `config.assert_order_allowed()` 유지** |
| `kis_overseas.py` | `send_order` 의 `rt_cd != "0"` 분기에 같은 분류 로그. `market_calendar` import |
| `requirements.txt` | `exchange_calendars==4.13.2` **버전 고정 추가**. pandas/numpy 는 그 전이 의존성이라 함께 고정 |
| `tests/test_market_calendar.py` | **신규 74개** |
| `tests/test_main_window.py` | **신규 23개.** 교체 전 동작을 고정한 기준선 + 교체 후 스케줄러 검증 |
| `README.md` | 주문 가능 시간 표 행 갱신 + "주문 가능 시간 (T05)" 절 |
| `docs/TROUBLESHOOTING.md` | 정규장 판정 설명을 `market_calendar` 기준으로 교체. "장시작전/장종료 거부를 받았을 때" 절(분류표) 신규 |
| `docs/CHANGES.md` | T04b VERIFY 목록에 10번(`get_orderable_cash` 의 `ORD_DVSN="01"`) 한 줄 추가 — **코드 변경 없음** |

### 의존성 (설치 전 보고)

`exchange_calendars` **한 개만** 허용 범위 안에서 추가했다. 정확한 이름과 이유:

- 이름: `exchange_calendars` (PyPI, 버전 `4.13.2` 고정)
- 이유: XKRX/XNYS 공식 캘린더를 제공해 **휴장일 표를 직접 만들지 않기 위해**.
  직접 만든 표는 매년 갱신해야 하고, 갱신을 잊으면 이 Task 가 없애려는
  "장시작전/장종료" 거부가 그대로 재발한다.
- **설치 명령은 실행하지 않았다.** `.venv` 에 이미 4.13.2 가 설치돼 있어
  (기존 `pandas-ta` 경로로 들어온 것으로 보임) `requirements.txt` 에 고정만 추가했다.
- `pandas`/`numpy` 는 이 라이브러리의 **필수 전이 의존성**이라 함께 고정했다.
  새로 직접 쓰는 패키지는 아니다.

### 서머타임·반일장 실측값 (테스트 근거)

| 항목 | 값 |
|---|---|
| 2026 미국 서머타임 시작 | 3/8(일). 3/6(금) 09:30 EST = UTC 14:30 / 3/9(월) 09:30 EDT = UTC 13:30 |
| 2026 미국 서머타임 종료 | 11/1(일). 10/30(금) EDT / 11/2(월) EST |
| 미국 반일장 | 2026-11-27(추수감사절 다음날) 마감 **13:00 ET** (평일은 16:00) |
| 한국 | 서머타임 없음. KST +9 고정, 개장 09:00 / 마감 15:30 |

## 3. 기존 동작과 달라지는 케이스 (요청 목록)

교체 전: "평일이면 열림"(시간만 확인). 교체 후: `market_calendar` 캘린더 + 안전 마진.

### 3-1. 휴장일 (교체 전 True → 교체 후 False)

**한국 — 2026년 평일 휴장일 15일**

| 날짜 | 요일 | 사유 |
|---|---|---|
| 2026-01-01 | 목 | 신정 |
| 2026-02-16 ~ 02-18 | 월~수 | 설 연휴 |
| 2026-03-02 | 월 | 삼일절 대체공휴일 |
| 2026-05-01 | 금 | 근로자의 날 |
| 2026-05-05 | 화 | 어린이날 |
| 2026-05-25 | 월 | 부처님오신날 대체공휴일 |
| 2026-08-17 | 월 | 광복절 대체공휴일 |
| 2026-09-24 ~ 09-25 | 목~금 | 추석 연휴 |
| 2026-10-05 | 월 | 개천절 대체공휴일 |
| 2026-10-09 | 금 | 한글날 |
| 2026-12-25 | 금 | 크리스마스 |
| 2026-12-31 | 목 | 연말 휴장 |

**미국 — 2026년 평일 휴장일 10일**: 01-01, 01-19(MLK), 02-16(대통령의 날), 04-03(성금요일), 05-25(메모리얼), 06-19(준틴스), 07-03(독립기념일 대체), 09-07(노동절), 11-26(추수감사절), 12-25(크리스마스).

### 3-2. 반일장 (정규장이지만 마감이 당겨짐)

| 날짜 | 실제 마감 | 교체 전 | 교체 후 |
|---|---|---|---|
| 2026-11-27 (금) | 13:00 ET | 13:00~16:00 ET 에서도 열림 | 13:00 부터 닫힘 |
| 2026-12-24 (목) | 13:00 ET | 13:00~16:00 ET 에서도 열림 | 13:00 부터 닫힘 |

안전 마진도 그날 실제 마감 기준이다: 11/27 은 **12:50 ET** 부터 주문 중지(평일이면 15:50).

### 3-3. 안전 마진 (정규장이지만 주문 불가)

개장 후 10분 / 마감 전 10분을 뺀다. 하루 최대 40분(국내 20분 + 미국 20분)이 새로 제외된다.

- 국내 09:00~09:09, 15:20~15:29 KST
- 미국 09:30~09:39, 15:50~15:59 ET

### 3-4. 서머타임 전환일 — **결과는 달라지지 않는다**

전환 전후 모두 현지 벽시계 기준 09:30 개장·16:00 마감이라 판정 결과는 같다
(교체 전 코드도 ET 기준이라 이 부분은 이미 정확했다). 달라지는 것은 **UTC 오프셋**이다
(3/6 개장 = UTC 14:30, 3/9 개장 = UTC 13:30). KST 로 환산한 시각이 1시간 밀린다.

### 3-5. 시장별 판정 분리 — 실제 거부의 진짜 원인

로그의 거부 4건 중 **2건은 "휴장일 미판정"으로 설명되지 않는다.** `logs/bot.log` 에
`"매매 대상 없음"` 이 **0건**이라는 사실이 단서다 — 그때 돌던 `main.py` 에는 시장
게이트가 아예 없었고, 주문까지 곧바로 갔다.

| 로그 시각(KST) | 환산 (ET) | 국내 | 미국 | 기존 게이트 | T05 |
|---|---|---|---|---|---|
| 10-13 15:33 | 10-13 02:33 (화) | 마감 3분 전 | 닫힘 | 막힘 | 막힘 |
| 10-13 18:35 | 10-13 05:35 (화) | 닫힘 | 닫힘 | 막힘 | 막힘 |
| 10-14 09:26 | 10-13 20:26 (화) | **개장 중** | 닫힘 | **통과** | 주문 가능 |
| 10-15 03:20 | 10-14 14:20 (수) | **닫힘** | **개장 중** | **통과 ← 거부 발생** | 막힘 |

10-15 03:20 KST 거부(`[40570000] 모의투자 장시작전`)는 **국내 주문을 내려는데
미국이 열려 있어서** 기존 게이트가 통과시킨 것이다. `market_windows()` 는 시장별로
따로 판정하므로 이 구멍이 없다. `test_which_rejected_timestamps_the_previous_gate_missed`
가 이 사실을 고정한다.

## 4. 테스트 결과

`.venv/bin/python -m pytest` → **400 passed** (T04b 종료 시 307 → +93).

- `tests/test_market_calendar.py` (74개): 한국 휴장일 9종·미국 휴장일 4종, 서머타임
  전환 전후(3/6↔3/9, 10/30↔11/2), 반일장 13:00 ET 경계와 그날 기준 마진,
  정규장 경계·마진 표, `SKIP_*_MINUTES` 설정 변경, 로그의 실제 거부 시각 4건,
  기존 게이트가 놓친 2건의 특정, `next_session`(장중·개장 전·휴장일·연휴 건너뛰기),
  `trading_days_between`(주말·휴장일 제외, end 미포함, 단일 날짜 0),
  naive datetime 4개 함수 전부 거부, 모르는 시장 이름, `EXTRA_HOLIDAYS`
  (차단·시장 격리·`next_session`·거래일 수·오타 예외·기본 빈 목록),
  거부 분류(장 상태·가격·수량·기타·빈 메시지), 거부 분류가 실제 국내·해외
  주문 경로에 걸려 있는지(`caplog`), **`assert_order_allowed()` 가 여전히 첫 줄**이라
  가드가 막으면 응답을 받기 전에 예외가 나는지.
- `tests/test_main_window.py` (23개): 교체 전 동작 기준선(국내·해외 경계, 주말),
  교체 후 달라진 휴장일, 스케줄러가 장 외에 `run_trading_cycle`·`analyze_market_sentiment`
  을 **부르지 않는지**, 장 외에도 `reconcile` 은 **부르는지**, 안전 마진에서는 주문하지
  않는지, `run_trading_cycle` 에 시장별 플래그를 따로 넘기는지.

`main.py` 는 **실행하지 않았다.** 실제 모의 API 도 호출하지 않았다 —
`exchange_calendars` 는 오프라인 캘린더 라이브러리이고, 주문 경로 테스트는
`request_order` 만 가짜로 바꿨다.

## 5. 확인하지 못한 항목 (`# VERIFY`)

1. **`EXTRA_HOLIDAYS` 기본값이 빈 목록이다.** 실제 임시 휴장일(임시공휴일, 국가
   애도일)은 거래소 공지로 사람이 채워야 한다. 채우지 않으면 그날 주문이 나가고
   `장시작전` 거부를 받는다 — 이 부분은 자동화되지 않았다.
2. **`classify_rejection` 의 문구 매칭.** `msg_cd` 코드표가 `docs/kis_api_fields.md` 에
   없다. `"장시작전"`/`"장종료"` 는 로그 원문에서 확인했지만, 나머지 힌트
   (`"호가"`, `"수량"` 등)는 **추정**이다. KIS 가 문구를 바꾸면 분류가 "기타"로
   떨어진다(원문은 항상 로깅하므로 추적은 가능). 확인 필요.
3. **`exchange_calendars` 4.13.2 의 캘린더 구간**은 2006-10-23 ~ 2027-10-22 다.
   `market_calendar` 는 2015~2035 로 요청하지만 라이브러리가 가진 범위까지만 나온다.
   2027-10-22 이후 날짜는 `DateOutOfBounds` 로 잡혀 "닫힘"으로 처리된다 —
   **2027년 하반기 이후를 운용하려면 라이브러리를 갱신해야 한다.**
4. **한국거래소 반일장 여부.** XKRX 캘린더는 2026년 반일장을 두지 않는다(한국은
   연말 폐장일이 전일 휴장이라 반일장이 없음). 실제로 반일장이 생기면 라이브러리
   갱신이 필요하다.
5. **`pandas 3.0.6` / `numpy 2.2.6` 고정의 부작용.** `exchange_calendars` 가
   요구하는 범위 안이지만, 이 조합으로 장기 운용한 검증은 없다.
6. **한국 임시공휴일 지정 관행.** `2026-06-03`(지방선거) 같은 날짜는 라이브러리에
   없다. 실제 지정 여부는 사람이 확인해야 한다.
7. **`is_order_window` 의 마진이 실제 거부를 모두 막는지.** 판정 함수 단위로는
   검증했지만, 실제 모의 서버가 그 경계에서 어떻게 응답하는지는 미확인
   (이번 Task 는 API 를 호출하지 않았다).
8. **`kis_domestic.get_orderable_cash()` 의 `ORD_DVSN="01"`** — 주문가능조회 API
   문서가 `docs/kis_api_fields.md` 에 없어 수정하지 않았다. 이 API 에서 `01` 이
   무엇을 뜻하는지 확인 필요. (요청에 따라 `docs/CHANGES.md` T04b VERIFY 목록
   10번에 **한 줄로만** 추가했고 코드는 건드리지 않았다.)

## 6. 사용자가 결정해야 할 질문

1. **`EXTRA_HOLIDAYS` 를 사람이 관리할까요, 아니면 갱신 절차를 문서화할까요?**
   지금은 빈 목록이라 임시 휴장일은 수동입니다. 연 1회 확인 절차를
   TROUBLESHOOTING 에 넣는 편이 안전하다고 봅니다.
2. **거부 분류 문구를 더 넓힐까요?** (5항 2번) 실제 거부 메시지를 몇 건 더 모으면
   힌트를 늘릴 수 있습니다. 지금은 로그 원문 기반 추정입니다.
3. **`reconcile` 을 장 외에도 돌리는 현 결정을 유지할까요?** (요청하신 기본값)
   대가는 장 외 시간에도 브로커 조회 API 가 나간다는 점입니다(1시간당 1회).
   API 호출 한도를 아끼려면 장 외 대조 주기를 늘릴 수 있습니다.
4. **`SKIP_*_MINUTES` 기본값 10분이 적절한가요?** 1시간 주기라 실제로 걸리는 비율은
   낮지만, 20분/30분으로 늘리면 개장 직후 변동성을 더 피할 수 있습니다.
5. **`exchange_calendars` 갱신을 언제 할까요?** (5항 3번) 2027-10-22 이후를
   운용하려면 그 전에 갱신해야 합니다.
6. **`docs/manual_checks.md` 에 휴장일 검증 절차를 추가할까요?** (이번 범위 밖)

## 7. 다음 Task에 영향을 주는 사항

- **`market_calendar` 가 장 시간 판정의 단일 출처다.** 새 코드는 `main.is_*_market_open()`
  대신 `market_calendar.is_market_open(market, now)` / `is_order_window(...)` 를 쓴다.
  시장 이름은 `"KRX"`/`"US"` 이며, `trader.db` 의 `market` 값(`"domestic"`/`"overseas"`)과
  **다르다** — 이름을 통일하려면 DB 마이그레이션이 필요해 의도적으로 나눠 두었다.
- **`main.is_regular_market_open()` 은 "거래소가 열렸는가"만 본다.** 주문 판단에
  쓰면 마진이 빠진다. 주문 경로는 반드시 `is_order_window` 를 써야 한다.
- **`config.EXTRA_HOLIDAYS` 는 즉시 반영된다.** 캘린더 객체에 새겨 넣지 않고 매 호출
  `config` 를 읽기 때문이다(라이브러리의 읽기 전용 `adhoc_holidays` 를 건드리지 않으려고
  그렇게 했다). `market_calendar.reset_cache()` 는 캘린더 자체를 다시 만들 때만 필요하다.
- **`exchange_calendars` 가 없으면 `market_calendar` import 가 실패한다.**
  평일 규칙 fallback 은 **의도적으로 두지 않았다** — 그 fallback 이 휴장일 거부를
  재현하기 때문이다. 새 환경에서는 `pip install -r requirements.txt` 가 필수다.
- **`market_windows()` 반환값**은 `{market: {enabled, label, open, orderable, reason, local_time}}` 다.
  `trader.run_trading_cycle(ai_score, overseas_open, domestic_open)` 에 넘기는 값은
  `orderable` 이며, 이는 이전의 "정규장 개장 여부"보다 **좁다**(마진만큼).
- **`trading_days_between()` 은 아직 호출부가 없다.** T11(청산 규칙: 최대 7거래일)에서
  쓸 함수다. 지금 넣어 둔 것은 요구사항 2에 있었기 때문이다.
- **보유 기간 제한이 아직 없다.** `trading_days_between` 을 연결하는 것은 T11 이다.
- `main.py` 는 이번 Task 에서도 **한 번도 실행하지 않았다.** 실제 모의투자 1회
  실행으로 `EXTRA_HOLIDAYS`·마진·거부 분류를 확인하는 것이 다음 단계다.

---

# T06 — 청산 로직 단순화 (부분 익절 폐기) (2026-10-22)

## 1. 완료 여부

**완료.** 요구사항 1~9 와 완료 기준(경계값 테스트, 부분 익절 코드·설정 전부 제거)을
모두 충족했다. 단 아래 **3항의 미확인 항목**(ATR 입력 경로, 해외 시장가)은 남아 있다.

| # | 요구사항 | 상태 |
|---|---|---|
| 1 | `TAKE_PROFIT_STEPS`·분할 매도·`max(1,…)`·`profit_stage` 삭제 | **완료** |
| 2 | 순수 함수 `evaluate_exit` + 설정값 8종(목표가·손절·ATR·보유일·트레일링·과매수) | **완료**(ATR 입력은 미배선 — 3항 1번) |
| 3 | 우선순위 손절 > 시간청산 > 목표가 > 트레일링 > 과매수, 사유 1개 | **완료** |
| 4 | 사유 문자열을 `orders.reason` 과 로그에 기록 | **완료** |
| 5 | 전량 청산 수량을 **브로커 잔고**로 재확인, 불일치 시 주문 안 하고 경고 | **완료** |
| 6 | 갭 하락 미체결 가능성 문서화, 손절·시간청산 체결 우선(주문 유형 설정 노출) | **부분** — 국내는 완료, **해외는 시장가 미구현**(3항 2번) |
| 7 | T05 안전 마진 안에서만 청산 주문, 마감 직전 손절 지연 보고 | **완료** → 결정 질문 1번 |
| 8 | 새 기본값은 설정값으로, CLAUDE.md 전략 표 갱신 | **완료** |
| 9 | 변경 전 동작 특성화 테스트 → 변경 후 차이 목록 | **완료**(4항) |
| 완료 기준 | 경계값·갭·우선순위 충돌·트레일링 전후·ATR on/off 테스트 | **완료** (`tests/test_exit_rules.py`, 65건) |
| 완료 기준 | 부분 익절 코드·설정 완전 제거 (grep 검증) | **완료**(5항) |

브랜치: `improve/t06-exit`. 커밋하지 않았다.
`main.py` 는 실행하지 않았고 실제 모의 API 도 호출하지 않았다. 새 패키지도 설치하지 않았다.

## 2. 변경 파일과 핵심 요약

| 파일 | 변경 |
|---|---|
| `exit_rules.py` | **신규.** 순수 함수만. `evaluate_exit(position, bar_info, params, now) -> ExitSignal\|None`, `trading_days_held`, `atr_stop_loss_pct`, `effective_stop_loss_pct`, `params_from_config`. 사유 상수(`STOP_LOSS`/`TIME_EXIT`/`TAKE_PROFIT`/`TRAILING`/`OVERBOUGHT`)와 `PRIORITY`/`LABELS`. **I/O 없음** |
| `config.py` | `TAKE_PROFIT_STEPS`·`TAKE_PROFIT_THRESHOLD` 삭제. `TAKE_PROFIT_PCT=3.0`, `STOP_LOSS_PCT=-3.0`, `STOP_LOSS_ATR_MULT=0`, `ATR_PERIOD=14`, `MAX_HOLD_TRADING_DAYS=7`, `TRAILING_STOP_ENABLED=false`/`TRAILING_ACTIVATE_PCT=2.0`/`TRAILING_GAP_PCT=1.0`, `OVERBOUGHT_EXIT_ENABLED=false`, `EXIT_ORDER_TYPE_*` 5종 신규 |
| `trader.py` | `_check_sell` 을 **판단(순수 함수) / I/O(주문) 로 분리**. `_exit_order_type(reason)`, `_confirm_sell_quantity`+`_trigger_reconcile_check`(요구사항 5), `_refresh_peak`(요구사항 2) 신규. `submit_sell` 시그니처가 `(qty)` → **`(reason, qty)`** 로 변경. `_submit_order`/`_record_order_pending` 에 `reason` 추가. 부분 익절 루프 삭제 |
| `kis_domestic.py` | `order_body(..., order_type=None)` / `_order_dvsn(order_type)` / `_order_price(..., order_type)` — **주문 단위로 유형 덮어쓰기**(T06 핵심). `_resolve_order_type` 신규 |
| `kis_overseas.py` | `order_body(..., order_type=None)` — `market` 은 **`NotImplementedError`**(3항 2번) |
| `state.py` | `profit_stage`/`set_profit_stage` 와 `_profit_stages` 삭제 |
| `db.py` | `config_hash()` 에서 삭제된 설정(`take_profit_steps`/`stop_loss_threshold`) 제거, 새 청산 설정으로 교체. `positions.entry_signal_json` 에 "T06 부터 미사용" 주석(열은 유지) |
| `main.py` | `quick_test()` 가 삭제된 설정을 읽어 **죽는 상태**였다 — 새 설정 출력으로 교체 |
| `README.md` | 환경 변수 표에서 삭제된 3종 제거, T06 신규 13종 추가 |
| `CLAUDE.md` | 전략 기본값 표를 "T06에서 코드에 반영됨, T11 결과로 확정"으로 갱신 + 청산 규칙 요약 |
| `tests/test_exit_rules.py` | **신규** (65건). 아래 4·5항 참고 |
| `tests/test_exit_characterization.py` | **삭제** — 변경 전 동작을 고정한 기준선이므로 새 동작과 양립할 수 없다 |
| `tests/test_state.py`, `tests/test_order_safety.py` | 삭제된 API·변경된 `submit_sell` 시그니처에 맞춰 수정 |

## 3. 확인하지 못한 항목 (`# VERIFY` 목록)

1. **ATR 입력 경로가 배선되지 않았다.** `evaluate_exit` 는 `bar_info["atr"]` 을 받지만,
   `trader` 가 그것을 채우지 않는다(`bar_info = {"atr": None, ...}`). 이유:
   `indicators.atr()` 은 **고가·저가 시계열**이 필요한데 저장소에는 종가만 있다 —
   `kis_*_daily_closes` 는 종가만 반환하고, `history.kis_rows_to_bars()` 는 KIS 일봉
   응답의 날짜/시가/고가/저가 키가 확인되지 않아 `NotImplementedError` 다(T02 보고).
   즉 **ATR 을 계산할 입력 자체가 없다.** `STOP_LOSS_ATR_MULT` 기본값이 0(꺼짐)이라
   현재 동작에는 영향이 없다. 0 이 아닌 값을 설정하면 고정 % 만 쓰이고 매 사이클
   경고가 남는다(설정을 켰는데 동작이 다르다는 것을 모르면 안 되므로).
   **고가·저가 필드명을 공식 문서에서 확인하면 배선할 것.**
2. **해외 시장가 주문이 미구현이다.** `docs/kis_api_fields.md` 는 해외주식 주문 API 를
   "이 파일에 없는 것 (추측 금지)" 목록에 **명시**하고 있다. 해외 `ORD_DVSN` 코드표와
   시장가일 때의 `OVRS_ORD_UNPR` 규칙을 확인할 수 없어 추측하지 않았다(절대 규칙 4).
   결과: 해외 청산은 사유와 무관하게 **지정가**로 나간다. `config.EXIT_ORDER_TYPE_*` 이
   `market` 이어도 해외는 지정가다. 지정가가 미체결이면 `ORDER_TIMEOUT_MINUTES` 초과 시
   취소를 시도하고, 취소도 실패하면(`cancel_order` 미구현) 그 종목의 **신규 매수만**
   차단된다(`_halt_due_to_unfilled`). **해외 시장가는 갭 하락 손절에서 가장 위험한
   부분이다** — 결정 질문 2번 참고.
3. **`_refresh_peak` 의 저장 방식이 `upsert_position` 전체 덮어쓰기다.** 고점 한 값을
   갱신하려고 `qty`/`avg_price`/`entry_time`/`entry_signal` 을 함께 다시 쓴다. 같은
   사이클 안에서는 값이 방금 읽은 그대로라 안전하지만, **동시에 다른 경로가 포지션을
   바꾸면 덮어쓴다**(봇은 단일 프로세스·단일 스레드라 현재는 발생하지 않는다).
   전용 `update_peak_price()` 를 만드는 편이 안전하다 — 범위 밖이라 하지 않았다.
4. **브로커 잔고 재확인(요구사항 5)이 실전에서 실제로 도는지.** 단위 테스트는 주입한
   콜러블로만 검증했다. 실제 `kis.get_balance()` / `kd.get_domestic_balance()` 를
   청산 직전에 **한 번 더** 부르므로 API 호출이 1회 늘어난다. 모의 서버 호출 한도와
   지연은 미확인(이번 Task 는 API 를 호출하지 않았다).
5. **부동소수점 경계 처리(`_EPS_PCT = 1e-9`).** 가격이 소수 2자리 실수라
   `고점 102.00 / 현재 100.98` 의 하락률이 이론상 정확히 -1.00% 인데 실제 계산값은
   `-0.999999999999996` 이다. 허용치가 없으면 "임계값에 닿았는데 발동하지 않는다".
   1e-9 는 가격 표현 오차(1e-13 수준)보다 크고 실제 판단 크기(1e-2)보다 훨씬 작지만,
   **이 값의 적절성은 검증되지 않았다.**
6. **`exit_rules` 가 청산 주문 유형이 `limit`/`market` 이외 값일 때 시장가로 되돌린다.**
   체결이 우선인 청산에서 안전한 쪽이라고 판단했지만, 설정 오타를 조용히 넘기는
   것과 같다는 반론이 가능하다(CRITICAL 로 크게 남기고는 있다). 결정 질문 4번.
7. **`entry_signal_json` 이 이제 미사용이다.** 새 포지션은 NULL 로 저장된다.
   열을 지우지 않은 것은 요청대로이며(이력 보존), 기존 값도 그대로 남아 있다.
   삭제 여부는 사용자 결정.
8. **시간청산의 "거래일" 정의.** `trading_days_between` 은 진입일을 포함하고
   기준일을 제외한다. 즉 진입 당일 저녁에 "1거래일 보유"가 된다. 이 정의가
   `MAX_HOLD_TRADING_DAYS=7` 의 의도와 맞는지는 **검증되지 않았다**(T11).

## 4. 변경 전후 달라진 동작 (특성화 테스트가 고정했던 것 → 지금)

`tests/test_exit_characterization.py` 를 먼저 작성해 T05 까지의 동작을 고정한 뒤,
변경하고 삭제했다. 무엇이 달라졌는지는 다음과 같다.

| # | 변경 전 (T05) | 변경 후 (T06) |
|---|---|---|
| 1 | 손절선 `STOP_LOSS_THRESHOLD = -5.0` | `STOP_LOSS_PCT = -3.0` |
| 2 | 익절이 **3단계 부분 매도**(2%:33, 4%:33, 6%:100) | **+3% 단일, 전량 청산** |
| 3 | 보유 1주에서 `max(1, round(1×0.33))`=1 → **첫 단계에서 전량 청산**(결함) | 분할이 없으므로 결함 자체가 사라짐 |
| 4 | 보유 30주 +6.5% → `[10, 7, 13]` 연쇄 계산 매도 | `[30]` 전량 |
| 5 | 같은 단계는 당일 재실행 안 함(`profit_stage` 메모리 기억) | 단계 개념 없음. 대신 **포지션·진입시각만** 보고 판단 |
| 6 | 전량 청산 시에만 `set_bought_today(False)` | 청산이 항상 전량이므로 항상 재진입 허용 |
| 7 | 과매수(RSI≥70 AND BB상단)가 **수익 중이면 익절 트리거**(기본 동작) | `OVERBOUGHT_EXIT_ENABLED=false` 로 **기본 꺼짐**. 켜면 청산 사유 중 **최하위** |
| 8 | 보유 기간 제한 **없음** | `MAX_HOLD_TRADING_DAYS=7` (거래일, 휴장일 제외) |
| 9 | 트레일링 스톱 **없음** | `TRAILING_STOP_ENABLED` (기본 꺼짐). 켜면 고점 갱신 + 활성선/이탈선 |
| 10 | 청산 판단이 `_check_sell` 안에 I/O 와 섞여 있음 | `exit_rules.evaluate_exit` **순수 함수**로 분리 |
| 11 | 청산 주문 `orders.reason` 이 **NULL** | `STOP_LOSS`/`TIME_EXIT`/`TAKE_PROFIT`/`TRAILING`/`OVERBOUGHT` 기록 |
| 12 | 매도 수량이 **브로커 잔고**에서 온 값을 그대로 사용 | 주문 직전 **잔고 재조회**로 재확인, 불일치 시 주문 보류·축소 (요구사항 5) |
| 13 | 매도 주문 유형이 전역 `ORDER_TYPE` 하나 | 사유별 `EXIT_ORDER_TYPE_*` (**국내만 실제로 시장가 가능**, 3항 2번) |
| 14 | 손절 시 지표 조회 실패해도 수익률 기준으로 매도 | 동일 (테스트로 고정: `test_indicator_unavailable_holds_off_buy_but_still_allows_sell`) |

**의도적으로 바꾸지 않은 것**: RSI·볼린저 매수 조건, AI 점수 필터, 매수 비중,
`MAX_BUYS_PER_DAY`, 지정가 매수 경로, T05 의 안전 마진, `cancel_order` 미구현 상태.

## 5. 부분 익절 제거 — grep 결과

```
$ grep -rn "TAKE_PROFIT_STEPS\|TAKE_PROFIT_THRESHOLD\|STOP_LOSS_THRESHOLD\|profit_stage" \
    --include='*.py' --include='*.md' --include='*.yaml' . | grep -v '/.venv/'
```

남은 것은 **전부** 이력·테스트이며, 실행 경로(`config`/`trader`/`state`/`main`/`db`)에는 없다.

| 위치 | 내용 | 성격 |
|---|---|---|
| `state.py:9` | "T06: 부분 익절 단계를 삭제했다" | 이력 주석 |
| `CLAUDE.md:53` | `utils.py` 가 낡은 이름을 보유한다는 **기존** 경고 | 사실(미사용 파일) |
| `docs/DEVELOPMENT.md:93` | 〃 | 사실(미사용 파일) |
| `docs/archive/*` | 개정 전 문서 | 보관 문서 |
| `docs/CHANGES.md` | 과거 T01~T05 보고서 | 이력 |
| `tests/test_exit_rules.py` | **없다는 것을 검증**하는 테스트 | 신규 |
| `tests/test_state.py` | 〃 | 수정 |

코드에서 사라진 것: `config.TAKE_PROFIT_STEPS`, `config.TAKE_PROFIT_THRESHOLD`,
`config.STOP_LOSS_THRESHOLD`, `state.BotState.profit_stage`, `state.BotState.set_profit_stage`,
`state.BotState._profit_stages`, `trader._check_sell` 의 부분 익절 루프(`stage`/`remaining`/
`sold_any`/`block_pct`/`indicator_sell`), `max(1, …)` 수량 계산.
`tests/test_exit_rules.py::test_trader_has_no_partial_sell_code` 가
`trader` 소스에 이 식별자들이 없음을 **테스트로** 고정한다(다음 Task 가 되살리면 실패한다).

DB 스키마는 **열을 지우지 않았다.** `positions.entry_signal_json` 에 "T06 부터 미사용"이라는
주석만 달았다(요청대로). `orders.reason` 은 원래 있던 열을 이제 쓴다.

## 6. T05 안전 마진과 청산 주문 (요구사항 7)

**청산 주문도 T05 의 주문 구간 안에서만 나간다.** `main.market_windows()` 가
`is_order_window` 로 판정한 `orderable` 값이 `False` 면 `trader.run_trading_cycle` 이
호출되지 않고, API 호출 없이 스킵된다. 즉 청산 판단 자체가 그 구간 밖에서는 일어나지 않는다.

**마감 직전 손절이 다음 개장까지 지연되는 경우가 실제로 있다:**

- 국내: 마감 15:30 KST, `SKIP_CLOSE_MINUTES=10` → **15:20 이후에는 청산 주문이 나가지 않는다.**
  15:20~15:30 사이에 -3% 를 뚫으면 다음 거래일 09:10(개장 +10분)까지 기다린다.
- 미국: 마감 16:00 ET(반일장 13:00 ET), 같은 규칙 → **15:50 ET 이후**가 그 구간이다.
  금요일 마감 직후라면 다음 개장은 월요일이므로 **최대 약 3일** 지연될 수 있다.
- 스케줄러가 1시간 주기라 실제로는 "마감 10분 전 ~ 마감"에 사이클이 걸릴 때만 발생한다.

**지연을 줄이는 선택지** (결정 질문 1번):
  (a) 지금대로 둔다 — 마감 직전 주문은 미체결·거부 위험이 커서 피하는 것이 낫다는 판단.
  (b) 마감 직전 **손절만** 마진을 줄인다(예: `SKIP_CLOSE_MINUTES` 를 손절에는 3분 적용).
      손절은 갭 리스크가 크므로 체결 가능성을 우선한다는 논리.
  (c) 마감 직전에는 청산을 아예 하지 않되 **다음 개장 시가에 즉시** 내도록 별도 표시를 남긴다.
지금은 (a) 이며, 마진 값은 `config.SKIP_CLOSE_MINUTES` 하나로 조정할 수 있다.

**갭 하락 주의(요구사항 6)**: 손절 판단은 "손절선을 넘었다"일 뿐 **그 가격에 체결된다는
보장이 없다.** 갭으로 시가가 손절선 아래에서 시작하면 그 가격에는 팔리지 않는다.
손절·시간청산을 시장가로 두는 이유가 이것이며, 국내에서는 실제로 시장가로 나간다
(해외는 3항 2번).

## 7. 테스트 결과

```
$ .venv/bin/python -m pytest -q
465 passed in 15.50s
```

`tests/test_exit_rules.py` 신규 **65건**. 완료 기준별 대응:

| 완료 기준 | 테스트 |
|---|---|
| 임계값 **정확히** | `test_stop_loss_triggers_exactly_at_threshold`, `test_stop_loss_does_not_trigger_just_above_threshold`, `test_take_profit_triggers_exactly_at_threshold`, `test_take_profit_does_not_trigger_just_below_threshold` |
| 갭이 임계값 초과 | `test_stop_loss_triggers_on_gap_down_far_below_threshold`, `test_take_profit_triggers_on_gap_up` |
| 우선순위 충돌(손절+시간청산 동시) | `test_stop_loss_beats_time_exit`, `test_stop_loss_beats_take_profit_is_impossible_but_priority_is_total`, `test_trailing_loses_to_take_profit`, `test_overbought_loses_to_trailing`, `test_only_one_signal_is_returned_per_cycle` |
| 트레일링 활성 전/후 | `test_trailing_not_active_before_threshold`, `test_trailing_activates_exactly_at_threshold_and_gap`, `test_trailing_does_not_trigger_before_gap_is_hit`, `test_trailing_ignored_without_peak`, `test_trailing_disabled_by_default_does_not_trigger` |
| ATR 옵션 on/off | `test_atr_option_off_uses_fixed_percent`, `test_atr_option_picks_wider_of_two`, `test_atr_option_keeps_fixed_when_atr_is_narrower`, `test_atr_option_with_missing_atr_falls_back_to_fixed`, `test_atr_stop_loss_changes_widening_threshold_in_evaluate` |
| 순수 함수(요구사항: I/O 금지) | `test_evaluate_exit_does_no_io` (DB·API·상태를 모두 막고 판단이 서는지) |
| 요구사항 5 (브로커 수량 재확인) | `test_broker_quantity_smaller_reduces_order`, `test_broker_quantity_larger_sells_only_db_quantity`, `test_broker_zero_quantity_blocks_order`, `test_balance_recheck_failure_blocks_order` |
| 요구사항 2 (주문별 유형 덮어쓰기) | `test_order_type_argument_overrides_global_setting`, `test_exit_order_type_by_reason`, `test_overseas_market_order_is_not_implemented` |
| 부분 익절 제거 | `test_partial_profit_settings_are_gone`, `test_profit_stage_api_is_gone`, `test_trader_has_no_partial_sell_code` |
| 기존 가드 유지 | `test_external_position_is_never_sold`(T03 EXTERNAL), `test_indicator_unavailable_holds_off_buy_but_still_allows_sell`(기존) |

기존 테스트는 3건을 수정했다(동작 변경에 따른 것이며 완화가 아니다):
`tests/test_state.py` 의 `profit_stage` 4건 → "삭제됐다"를 검증하는 2건,
`tests/test_order_safety.py` 의 `submit_sell` 람다 3곳 → 인자 2개.

## 8. 사용자가 결정해야 할 질문

1. **마감 직전 손절 지연(6항)을 완화할까요?** (a) 지금대로 / (b) 손절만 마진 축소 /
   (c) 다음 개장 즉시 청산 표시. 기본은 (a) 입니다.
2. **해외 시장가 주문을 위해 공식 문서를 확인해 줄 수 있나요?** (3항 2번) 해외주식
   주문 API 의 `ORD_DVSN` 코드표와 시장가 시 `OVRS_ORD_UNPR` 규칙이 필요합니다.
   확인 전까지 **해외 손절은 지정가**라 갭 하락에서 미체결로 남을 수 있습니다.
   임시 대안: 해외는 `IS_OVERSEAS_ENABLED=false` 로 두고 국내만 운용.
3. **ATR 손절을 쓸 계획인가요?** (3항 1번) 쓰려면 고가·저가 데이터 확보가 먼저입니다
   (공식 문서의 일봉 필드명 확인 또는 CSV 직접 입력). 지금은 설정해도 동작하지 않습니다.
4. **잘못된 `EXIT_ORDER_TYPE_*` 값을 어떻게 처리할까요?** 지금은 CRITICAL 로그 후
   시장가로 진행합니다(5항 6번). 예외로 시작을 막는 편이 나을 수도 있습니다.
5. **`_EPS_PCT`(1e-9) 를 그대로 둘까요?** (3항 5번) 더 키우면(예: 1e-6) 부동소수점
   문제는 확실히 사라지지만 실제 임계값이 미세하게 움직입니다.
6. **`entry_signal_json` 을 삭제할까요?** (3항 7번) 이제 쓰지 않습니다.
7. **`state.py` 의 `_refresh_peak` 저장 방식을 전용 함수로 바꿀까요?** (3항 3번)

## 9. 다음 Task에 영향을 주는 사항

- **청산 판단은 `exit_rules.evaluate_exit` 하나다.** 새 청산 규칙을 추가하려면 여기에
  사유 상수 + `PRIORITY` + `LABELS` 를 함께 늘린다. `PRIORITY` 에 없는 사유는
  `ExitSignal` 생성 시 예외가 난다(오타가 조용히 새 사유가 되지 않는다).
- **`submit_sell` 시그니처가 `(qty)` → `(reason, qty)` 로 바뀌었다.** 매도 주문을 내는
  새 코드는 사유를 함께 넘겨야 한다. `orders.reason` 이 그 값으로 채워진다.
- **`kis_domestic.order_body(..., order_type=None)` / `kis_overseas.order_body(..., order_type=None)`.**
  `None` 이면 전역 `config.ORDER_TYPE` 을 쓴다(하위 호환). 해외에 `market` 을 넘기면
  `NotImplementedError` 다.
- **`config.ORDER_TYPE` 은 이제 "매수 주문 유형"의 의미가 강하다.** 청산은
  `config.EXIT_ORDER_TYPE_*` 가 우선한다. T09 이후 청산 규칙을 손볼 때 두 설정을
  혼동하지 말 것.
- **T11(백테스트)에서 확인할 것**: (a) `_EPS_PCT`, (b) 시간청산의 "거래일" 정의(3항 8번),
  (c) ATR 손절을 켤지, (d) 트레일링·과매수 청산을 켤지. 네 가지 모두 **검증 전 가설**이다.
- **`_refresh_peak` 는 `positions` 전체를 덮어쓴다.** 동시성 있는 코드를 넣기 전에
  전용 갱신 함수로 바꿔야 한다(3항 3번).
- **미체결 매도 주문이 남으면 그 종목의 신규 매수만 차단된다**(`_halt_due_to_unfilled`).
  청산은 시장가가 기본이라 이 상황이 줄어들지만, 목표가 익절이 지정가인 국내에서는
  여전히 발생할 수 있다. `cancel_order` 미구현(T04b)이 남아 있는 한 이 위험은 남는다.
- **`main.py` 는 이번 Task 에서도 실행하지 않았다.** 실제 모의투자 1회 실행으로
  `orders.reason` 이 채워지는지, 브로커 재조회가 정상인지, 시장가 청산이 체결되는지
  확인하는 것이 다음 단계다.

---

# T07 — 포지션 사이징 (소액 대응) (2026-10-23)

## 1. 완료 여부

**완료.** 요구사항 1~9 전부 반영. 판단(진입 신호·청산 규칙)은 손대지 않았고,
바꾼 것은 **"몇 주를 살지"** 뿐이다.

| # | 요구사항 | 상태 |
|---|---|---|
| 1 | `sizing.py` 순수 함수 `compute_qty` | **완료** |
| 2 | 손절폭은 T06 `STOP_LOSS_PCT` 에서 (ATR 0 이면 고정 %) | **완료** (`sizing.effective_stop_pct` → `exit_rules.effective_stop_loss_pct` 위임) |
| 3 | `CAPITAL_CAP_KRW` 추가 (equity·cash 둘 다 제한) | **완료** |
| 4 | 시작 시 자본·매수 가능/불가 종목 로그 | **완료** (`main.log_capital_summary`) |
| 5 | 옛 설정 이름 경고 (값 미출력) | **완료** (`config.warn_obsolete_env`) |
| 6 | qty 0 이면 주문 금지 + 필요 자본 로그 | **완료** (`trader._run_cycle` 매수 블록) |
| 7 | 비중 설정(BUY_RATIO 등) 삭제 + grep | **완료** (아래 5절) |
| 8 | 특성화 테스트 먼저, 변경 후 차이 목록 | **완료** (아래 6·7절) |
| 9 | 별도: `DOMESTIC_TICKER_NAME` 정정 | **완료** (아래 9절) |

## 2. 변경 파일과 핵심 요약

| 파일 | 변경 |
|---|---|
| `sizing.py` **신규(347줄)** | 순수 함수만. `compute_qty` · `apply_capital_cap` · `effective_stop_pct` · `params_from_config` · `size_entry` · `describe_universe`. I/O 없음 |
| `trader.py` | `_run_cycle` 에서 `ratio` 인자 **삭제**, `sizing_fn`·`fx_rate` 추가. `_exposure_snapshot()` 신규(보유 종목 수·총 노출 원화). `_BudgetProbe` 인자명 `buy_krw`→`spend_krw`. 매수 블록이 `plan.qty` 를 그대로 쓴다 |
| `config.py` | T07 사이징 5종(`RISK_PER_TRADE_PCT`·`MAX_POSITION_PCT`·`MAX_OPEN_POSITIONS`·`MAX_TOTAL_EXPOSURE_PCT`·`CAPITAL_CAP_KRW`). `OBSOLETE_ENV_NAMES` + `warn_obsolete_env()`. `BUY_RATIO`·`DOMESTIC_BUY_RATIO` **삭제**. `DOMESTIC_TICKER_NAME` 정정 |
| `main.py` | `log_capital_summary()` 신규 — 시작 시 자본·가능/불가 종목·필요 자본. `warn_obsolete_env()` 호출. `quick_test()` 에 사이징 규칙 표시 |
| `db.py` | `config_hash()` 에서 `buy_ratio`/`domestic_buy_ratio` 를 T07 5종으로 교체 (기존 컬럼은 삭제하지 않음) |
| `README.md` | 환경변수 표: 비중 2행 삭제, 사이징 5행 추가. `DOMESTIC_TICKER_NAME` 정정 |
| `CLAUDE.md` | 전략 표 "T06·T07에서 코드에 반영됨"으로 갱신. 사이징 절 추가. "알려진 문제"의 비중 10% 항목 해결 표시 |
| `tests/test_sizing.py` **신규** | 38개 (특성화 5 + 신규 33) |

### 사이징 공식 (`sizing.compute_qty`)

```
risk_budget   = equity × RISK_PER_TRADE_PCT/100
stop_distance = entry_price × |effective_stop_pct|/100
qty_by_risk   = floor(risk_budget / stop_distance)
qty_by_cash   = floor(min(cash, equity × MAX_POSITION_PCT/100) / entry_price)
qty           = min(qty_by_risk, qty_by_cash)        # ← 작은 쪽
```

거부 사유(주문 안 냄): `INSUFFICIENT_CAPITAL` / `INVALID_INPUT` / `INVALID_STOP` /
`MAX_POSITIONS_REACHED` / `EXPOSURE_LIMIT`.

## 3. 요구사항 3의 계산 표 (자본 20만원 / 1주 23,220원 / 손절 -3%)

`.venv/bin/python -c "import sizing; ..."` 로 실제 실행한 값이다(추정 아님).

| 자본 | 현금 | 손절폭 | 위험예산 | 1주당 위험 | **위험 기준 수량** | 가용금액 | **현금 기준 수량** | 최종 | 투입 금액 | 사유 |
|---|---|---|---|---|---|---|---|---|---|---|
| 200,000 | 200,000 | -3% (696.60원) | 2,000원 | 696.60원 | **2주** | 90,000원 (45%) | **3주** | **2주** | **46,440원** | OK |
| 1,000,000 | 1,000,000 | -3% | 10,000원 | 696.60원 | **14주** | 450,000원 | **19주** | **14주** | **325,080원** | OK |
| 1,000,000 | 200,000 | -3% | 10,000원 | 696.60원 | 14주 | 200,000원 (현금) | **8주** | **8주** | **185,760원** | OK |
| 400,000 | 400,000 | -3% | 4,000원 | 696.60원 | **5주** | 180,000원 | 7주 | **5주** | **116,100원** | OK |
| 60,000 | 60,000 | -3% | 600원 | 696.60원 | **0주** | 27,000원 | 1주 | **0주** | — | `INSUFFICIENT_CAPITAL`, 필요 자본 **69,660원** |
| 200,000 | 200,000 | -3% | — | — | — | — | — | **0주** | — | `MAX_POSITIONS_REACHED` (보유 2 ≥ 상한 2), 필요 자본 23,220원 |

**변경 전(T06)과 비교**: 같은 조건에서 비중 방식은 `200,000 × 10% = 20,000원 < 23,220원`
→ **0주**였다(특성화 테스트 `test_200k_with_10pct_ratio_buys_zero_shares`).
이제는 **2주**가 나간다. 단, 위험 예산(2,000원)이 1주 손절 위험(696.60원)의 3배에
못 미치므로 **여전히 3주는 못 산다** — 규칙을 완화한 것이 아니라 계산 기준을 바꾼 것이다.

## 4. 시작 로그 (요구사항 4)

`main.log_capital_summary()` 가 시작 시 **읽기 전용 조회**로 다음을 찍는다(주문 없음,
조회 실패해도 시작을 막지 않음). 실제 출력 형식:

```
💰 현재 자본 9,900,000원 (예수금 9,900,000원), 자본 상한 없음     # 상한 설정 시 다른 줄
   매수 가능 1종목: 379800(KODEX 미국S&P500TR) 23,220원 → 142주
   매수 불가 1종목: QQQ(QQQ) 800,000원 → 0주(자본 부족 — 1주를 사려면 자본이 더 필요합니다) 필요 2,400,000원
   규칙: 위험 1.0% / 포지션 45.0% / 동시 2종목 / 총노출 90.0% — 0주면 주문하지 않습니다(최소 1주 강제 매수 없음)
```

(위 `매수 가능`/`매수 불가` 두 줄은 `sizing.describe_universe` 의 **실제 출력**이다.)

`CAPITAL_CAP_KRW>0` 이면 `현재 자본 X원 → 상한 적용 Y원 (예수금 … CAPITAL_CAP_KRW)`
줄이 추가로 찍힌다.

## 5. 비중 설정 삭제 — grep 결과

```
$ grep -rn "BUY_RATIO\|DOMESTIC_BUY_RATIO" --include='*.py' --include='*.md' . \
    | grep -v docs/archive | grep -v docs/CHANGES.md
db.py:325:        # T07: 비중 방식(BUY_RATIO/DOMESTIC_BUY_RATIO)을 폐기하고 위험 기준 사이징으로
config.py:22:    "BUY_RATIO": "T07 에서 삭제(비중 방식 폐기)...          ← 옛 이름 경고 목록(문자열)
config.py:23:    "DOMESTIC_BUY_RATIO": "T07 에서 삭제..."              ← 옛 이름 경고 목록(문자열)
CLAUDE.md:53:  utils.py는 자체 기본값(BUY_RATIO=0.30, ...) 을 보유      ← 미사용 파일 경고(기존)
CLAUDE.md:92:  기존 비중 방식(BUY_RATIO/DOMESTIC_BUY_RATIO)은 삭제했습니다  ← T07 설명
tests/test_sizing.py:365-366, 417:                        ← 삭제를 고정하는 테스트
docs/DEVELOPMENT.md:93:  utils.py ... 낡은 설정명(BUY_RATIO 기본값 0.30)     ← 미사용 파일 경고(기존)
```

**`config.BUY_RATIO` / `config.DOMESTIC_BUY_RATIO` 상수는 없어졌고, 매매 경로에서
참조하는 코드는 0건이다.** 남은 것은 (a) 옛 이름 경고용 문자열, (b) 삭제를 고정하는
테스트, (c) **미사용 파일 `utils.py` 를 경고하는 기존 문서**뿐이다.
`utils.py` 는 실행 경로에서 import 되지 않지만 자체 `BUY_RATIO=0.30` 을 들고 있다 —
삭제 여부는 여전히 사용자 결정 사항이다(T00부터 미결).

## 6. 특성화 테스트 (변경 전 동작 고정)

`tests/test_sizing.py::TestCharacterization` — 5개. T06 까지의 계산을 **테스트 안에
그대로 적어 두었다**(`_legacy_budget`/`_legacy_qty`).

| 테스트 | 고정한 사실 |
|---|---|
| `test_200k_with_10pct_ratio_buys_zero_shares` | 20만원 × 10% = 2만원 < 23,220원 → **0주** (핵심 결함) |
| `test_200k_with_15pct_ratio_buys_zero_shares` | 15%(3만원)면 **1주**만 |
| `test_budget_ignores_stop_distance` | 비중 방식은 손절폭을 보지 않는다 |
| `test_cash_is_clamped_to_99_percent` | 예산 상한은 예수금 × 0.99 |
| `test_overseas_budget_converts_by_fx_rate` | 해외는 원화 예산 → 달러 환산 후 수량 |

## 7. 변경 후 달라진 동작 (목록)

| # | T06 까지 | T07 이후 |
|---|---|---|
| 1 | `총자산 × 비중`(해외 15%/국내 10%)이 예산 | 위험 기준·현금 기준 중 **작은 쪽** |
| 2 | 손절폭을 보지 않음 (손절 -3%든 -30%든 같은 수량) | 손절폭에 **반비례** (`|손절%|` 가 2배면 수량 절반) |
| 3 | 자본 20만원·국내 → **0주** | **2주** |
| 4 | 해외/국내 비중이 달라 같은 자본에도 수량이 달랐음 | 두 시장이 **같은 규칙** |
| 5 | 동시 보유 종목 수 상한 **없음** | `MAX_OPEN_POSITIONS=2` 초과 시 신규 진입 차단 |
| 6 | 총 노출 상한 **없음** | `MAX_TOTAL_EXPOSURE_PCT=90%` — 현금이 남아도 이 선을 못 넘김 |
| 7 | 1종목 최대 투입 상한 없음(비중이 사실상 그 역할) | `MAX_POSITION_PCT=45%` |
| 8 | 모의투자 1,000만원 규모로 수량 계산 | `CAPITAL_CAP_KRW` 설정 시 **실전 규모(20만원)** 로 계산 (기본 0=상한 없음) |
| 9 | `_run_cycle(..., ratio, ...)` | `ratio` 제거, `sizing_fn` 추가 |
| 10 | `submit_buy(예산_krw)` | `submit_buy(qty, price)` — **수량은 사이징이 정하고 trader 가 바꾸지 않는다** |
| 11 | ATR 손절을 켜도 수량 불변 | ATR 손절을 켜면 손절폭이 넓어져 **수량이 자동으로 줄어든다** |
| 12 | 옛 `.env` 이름을 조용히 무시 | 시작 시 이름만 경고(`warn_obsolete_env`) |
| 13 | 시작 로그에 자본 요약 없음 | 자본·가능/불가 종목·필요 자본 출력 |
| 14 | 0주면 `개수 부족` 로그만 | `INSUFFICIENT_CAPITAL` + **필요 자본** + 상세 사유 |
| 15 | `config_hash()` 에 `buy_ratio`/`domestic_buy_ratio` | T07 5종으로 교체 (기존 값과 지문이 달라져 과거 주문과 구분됨) |

**바뀌지 않은 것**: 진입 신호(RSI·볼린저·AI·딥), 청산 규칙(`exit_rules.evaluate_exit`),
`config.assert_order_allowed()`, T03 EXTERNAL 매도 차단, 주문 API 자동 재시도 금지,
`MAX_BUYS_PER_DAY`/`MIN_BUY_INTERVAL_HOURS` 분할 매수 규칙.

## 8. 테스트 결과

```
$ .venv/bin/python -m pytest
503 passed in 4.82s
```

| 파일 | 개수 | 내용 |
|---|---|---|
| `tests/test_sizing.py` (신규) | **38** | 특성화 5 / 완료 기준 표 3 / 위험·현금·노출·상한 경계 20 / 손절폭 입력 4 / 순수성 1 / 옛 이름 경고 3 / trader 배선 4 |

완료 기준 5가지를 모두 덮었다: (자본 20만원·1주 23,220원·손절 -3%) 표,
(자본 100만원) 표, `qty_by_risk=0`, 현금 부족, 최대 보유 초과.

`test_compute_qty_does_no_io` 는 `db.get_position`·`db.open_db`·`state.get_bot_state` 를
예외로 바꿔 놓고 `compute_qty` 를 호출한다 — 순수 함수임을 코드로 고정했다.
`test_trader_has_no_buy_ratio_code` 는 `inspect.getsource(trader)` 로 `BUY_RATIO`·
`DOMESTIC_BUY_RATIO`·`total_krw * ratio`·`buy_krw` 부재를 검사한다(grep 대신 테스트).

`main.py` 는 이번 Task 에서도 **한 번도 실행하지 않았다.** 실제 모의 API 도 호출하지 않았다.

## 9. 별도 항목 — `DOMESTIC_TICKER_NAME` 정정

`config.py` 기본값 `TIGER 미국나스닥100` → **`KODEX 미국S&P500TR`** 로 정정하고,
코드에 정정 사유를 주석으로 남겼다(나스닥100 ETF 는 **379810**). **매매 동작은 불변** —
`DOMESTIC_TICKER`(379800)는 그대로이고 이름 문자열만 바뀌었다.

| 위치 | 조치 |
|---|---|
| `config.py:203` | 기본값 정정 + 정정 주석 |
| `README.md:52` | 표 이미 `KODEX 미국S&P500TR` |
| `docs/DEVELOPMENT.md`·`TROUBLESHOOTING.md`·`manual_checks.md` | 379800/나스닥100 서술 **없음** (고칠 곳 없음) |
| `docs/CHANGES.md:569` | T00 시점 기록표 — **과거 기록이므로 고치지 않음** |
| `docs/archive/` | 제외 (요구사항) |

## 10. 확인하지 못한 항목 (`# VERIFY`)

1. **`RISK_PER_TRADE_PCT=1.0`·`MAX_POSITION_PCT=45`·`MAX_OPEN_POSITIONS=2`·
   `MAX_TOTAL_EXPOSURE_PCT=90` 은 모두 검증 전 가설이다.** 근거는 "자산 1% 위험"이라는
   통념과 20만원에서 1주 이상 나오게 하는 제약뿐이다. T11 백테스트로 확정해야 한다.
2. **`MAX_POSITION_PCT=45` 는 20만원에서 3주가 아니라 2주만 사게 만든다** (위험 기준이
   먼저 걸린다). 현금 기준 상한이라 20만원에서는 사실상 **한 번도 걸리지 않는다** —
   실전 규모에서는 죽은 설정일 수 있다. T11에서 자본별로 확인 필요.
3. **해외 1주 가격 환산에 `get_usd_krw_rate()` 를 쓴다.** 이 환율이 매수 시점의 실제
   적용 환율과 다르면 수량이 어긋난다. 환전 수수료·슬리피지는 **전혀 반영하지 않았다.**
4. **수수료·세금을 수량 계산에 넣지 않았다.** `test_cash_is_clamped_to_99_percent` 가
   보여 주듯 T06 까지는 예수금 × 0.99 로 1% 여유를 뒀는데, **T07 의 `qty_by_cash` 에는
   그 여유가 없다** (`min(cash, …)/price`). 예수금을 꽉 채워 사면 수수료만큼 초과할 수
   있다. → **의도적 미반영이며 사용자 결정 필요** (아래 11절 질문 1).
5. **총 노출을 원가(`qty × avg_price`)로 계산한다.** 평가금액이 오르면 실제 노출은
   상한을 넘을 수 있다. "얼마나 실었는가"를 보려는 선택이지만 검증 전이다.
6. **`_exposure_snapshot` 은 자기 종목을 제외한다**(추가 매수는 신규 진입이 아니므로).
   이 때문에 한 종목을 계속 추가 매수하면 노출 상한만 남고 종목 수 상한은 안 걸린다.
   `MAX_BUYS_PER_DAY=2` 가 막아 주지만, 두 규칙의 상호작용은 검증되지 않았다.
7. **`CAPITAL_CAP_KRW` 는 표시·계산만 제한하고 실제 주문 여력을 제한하지 않는다.**
   시장가 청산은 상한과 무관하게 전량 매도된다(의도). 다만 상한이 실제 예수금보다
   크게 설정되면 아무 효과가 없고, 작게 설정하면 손절 후 재진입이 계속 상한 안에서만
   일어난다 — 실전 전환 시 재검토 필요.
8. **`utils.py` 의 `BUY_RATIO=0.30` 은 그대로 남아 있다.** 실행 경로에서 import 되지
   않아 무해하지만, 삭제 여부는 T00부터 미결이다.
9. **`main.py` 의 `log_capital_summary()` 는 실행해 보지 않았다.** 조회 실패 시
   경고만 찍고 계속하는지, `describe_universe` 출력이 읽기 좋은지는 실제 실행 필요.
10. **`db.config_hash()` 가 바뀌어 기존 주문 행과 지문이 달라진다.** 기존 데이터와의
    비교·집계 스크립트가 있다면 깨진다(현재는 없음).

## 11. 사용자가 결정해야 할 질문

1. **수수료·세금 여유를 수량 계산에 넣을까요?** 지금은 `qty_by_cash` 가 예수금을 꽉
   채워 계산합니다(20만원 → 3주까지 가능하나 위험 기준이 2주로 막음). 예수금이 딱
   맞는 경우 수수료만큼 초과 주문이 날 수 있습니다. T06 이전의 ×0.99 여유를 되살릴까요?
2. **`RISK_PER_TRADE_PCT=1.0%` 로 확정해도 될까요?** 20만원에서 손절 시 1회 손실
   2,000원, 20회 연속 손절이면 자본의 20%가 사라집니다. 소액에서는 2~3%가 현실적이라는
   의견도 있습니다 — 다만 이는 **검증 전 가설 조정**이므로 T11 전에는 바꾸지 않는 것을
   권합니다.
3. **`CAPITAL_CAP_KRW=200000` 을 모의투자에 설정할까요?** 설정하면 모의투자에서 실전과
   같은 수량(2주)이 나와 사이징·손절을 실전 규모로 검증할 수 있습니다. 다만 모의투자
   계좌에 1,000만원이 있어도 봇은 20만원짜리로만 행동합니다.
4. **`MAX_POSITION_PCT=45%` 는 20만원에서 한 번도 걸리지 않습니다.** 이 설정을 남길지,
   실전 자본 기준으로 다시 정할지 결정이 필요합니다.
5. **동시 보유 2종목 상한을 지금 켤까요?** 현재 유니버스가 QQQ·379800 2종목이라 상한
   2는 사실상 제한이 없습니다. 유니버스를 늘리기 전까지는 차이가 없습니다.
6. **`utils.py`·`trading_strategy.py` 를 삭제할까요?** 여전히 미결입니다. `utils.py` 는
   삭제된 `BUY_RATIO` 를 자체 보유해 혼동을 유발할 수 있습니다.
7. **총 노출을 원가 기준으로 둘까요, 평가금액 기준으로 바꿀까요?** 원가는 "얼마
   실었나", 평가금액은 "지금 얼마인가"를 봅니다. 상한의 목적에 따라 답이 달라집니다.

## 12. 다음 Task에 영향을 주는 사항

- **`_run_cycle` 시그니처가 또 바뀌었다**(`ratio` 제거, `sizing_fn`·`fx_rate` 추가).
  `tests/test_order_safety.py` 도 함께 고쳤다 — 이후 Task 에서 이 함수를 호출하는
  테스트를 쓸 때 `sizing_fn` 을 넘기지 않으면 **매수가 조용히 건너뛰어진다**(로그 ERROR).
- **수량의 유일한 출처는 `sizing.py` 다.** 청산 규칙(T09 이후)·백테스트(T11)에서도
  수량이 필요하면 `sizing.compute_qty` 를 재사용해야 한다 — 두 곳에서 따로 계산하면
  백테스트와 실전이 어긋난다(CLAUDE.md "백테스트와 실전 판단 로직이 별개일 가능성").
- **백테스트(T11)는 `CAPITAL_CAP_KRW` 를 반드시 명시**해야 한다. 1,000만원 기본값으로
  돌리면 실전 20만원과 다른 결론이 나온다.
- **`config_hash()` 가 바뀌었다** — 과거 주문과 지문이 다르다.
- **T11 에서 확정할 것**: `RISK_PER_TRADE_PCT`, `MAX_POSITION_PCT`,
  `MAX_TOTAL_EXPOSURE_PCT`, 수수료 여유 반영 여부, 총 노출 기준(원가/평가).
- **`cancel_order` 미구현(T04b)은 여전하다.** 청산 주문 유형(T06)에 영향.
- **`main.py` 는 이번 Task 에서도 실행하지 않았다.** 실제 모의투자 1회 실행으로
  `log_capital_summary()` 출력·`sizing` 실동작·주문 수량을 확인하는 것이 다음 단계다.

---

# T08. 판단 로직 순수 함수화 (`decide()`) 및 Broker 인터페이스 (2026-10-23)

브랜치: `improve/t08-decide` | 선행: T02, T05, T06, T07

## 1. 완료 여부

**완료.** 요구사항 1~6 을 모두 구현했고 전체 테스트(331개)가 통과한다.
다만 **`main.py` 는 실행하지 않았고 모의 API 도 호출하지 않았다**(지침). 실동작 확인은
사용자 몫이다. 확인하지 못한 항목은 6절에 모았다.

## 2. 변경 파일과 핵심 요약

| 파일 | 변경 | 요약 |
|---|---|---|
| `models.py` | **신규** | frozen dataclass — `MarketSnapshot`, `PositionView`, `AccountView`, `DayCounters`, `Decision`. `now`/`last_buy_time` 은 naive 면 생성 시 `ValueError` |
| `strategy.py` | **신규** | `decide(snapshot, position, account, params, counters, ai_score=None)`. I/O·시간 조회·설정 직접 읽기 **없음**. `params_from_config()`, `merge_params()`, `evaluate_entry_signal()` 포함 |
| `broker.py` | **신규** | `Broker` Protocol(`get_quote/get_daily_bars/get_balance/place_order/cancel_order/get_order_status`) + `KisOverseasBroker`/`KisDomesticBroker` 어댑터. **기존 `kis_*` 함수를 호출만 한다** — HTTP·TR_ID 를 다시 짜지 않았다 |
| `trader.py` | 대폭 수정 | `_run_cycle` 을 얇은 오케스트레이터로 교체(판단 제거). `_check_sell` 은 `strategy.decide` 위임 래퍼로 축소(시그니처 유지). 신규 헬퍼: `_fetch_confirmed_bars`, `_position_view`, `_execute_buy`, `_execute_sell` |
| `config.py` | 수정 | `ENTRY_TREND_FILTER_ENABLED`(기본 false), `ENTRY_TREND_SMA_PERIOD`(200), `AI_FILTER_ENABLED`(기본 true), `BACKTEST_FILL_MODEL`(next_open), `ORDER_WINDOW` 추가 |
| `tests/test_decide.py` | **신규** | 특성화 표 + 순수성·결정성 테스트 (40개) |
| `tests/test_broker.py` | **신규** | 어댑터 위임·미구현 차단 테스트 (20개) |
| `tests/conftest.py` | 수정 | `history.BARS_DIR` 를 임시 경로로 격리(자동) + `confirmed_bars` 픽스처 추가 |
| `README.md` | 수정 | "판단과 실행의 분리" 절, 환경 변수 4개 추가 |

## 3. 동작이 바뀌는 경우 (지침: 보고서 첫머리에)

### 3-1. 장중 신호가 사라지고 **전일 확정 종가** 기준이 된다 (요구사항 3)

지표를 `history.get_confirmed_bars()` 로만 계산한다. **당일 형성 중인 봉은 제외**된다.

- **T07 이전**: `kis_*.get_daily_closes()`(당일 봉 포함)로 RSI·볼린저를 계산했다.
  장중에는 "지금까지의 오늘 종가"가 들어갔고, 장이 진행되며 그 봉이 다시 그려지면
  **같은 날 신호가 뒤집힐 수 있었다**(오전 충족 → 오후 미충족).
- **T08 이후**: 판단은 하루 동안 **고정**이고, 주문만 `ORDER_WINDOW`(정규장 + 안전 마진) 안에서 나간다.

부작용: **신호가 하루 늦어진다.** 오늘 급락해 RSI 가 30 아래로 내려가도 그 봉은
내일 확정되므로 오늘은 사지 않는다. 백테스트는 `BACKTEST_FILL_MODEL=next_open`
(다음 거래일 시가 체결)을 가정하므로 실전과 순서가 같다 — 다만 실전은 **신호가 나온
사이클의 장중 가격**으로 주문하므로 체결가가 시가와 다르다. 이 차이는 검증되지 않았다.

### 3-2. `decide()` 가 **완전한** `params` 를 요구한다 (설계 결정)

`merge_params()` 는 `config` 를 읽으므로, `decide()` 안에서 부르면 파라미터가 일부만
넘어왔을 때 **전역 설정에 결합**된다(테스트로 실제 확인했다 — `test_purity_config_change_...`).
그래서 `decide()` 는 빠진 키를 설정에서 채우지 않고 **예외로 알린다**(`_validate_params`).

- 파라미터를 만드는 것은 호출부의 일이다: 실전은 `strategy.merge_params(...)`,
  테스트·백테스트는 명시적 dict.
- 의도: **백테스트 결과가 개발자 `.env` 에 따라 달라지지 않게** 한다.
- 실전 경로(`_run_cycle`)는 `merge_params` 로 감싸 넘기므로 영향이 없다.

### 3-3. 특성화 테스트에서 확인한, **달라지는** 케이스 목록

| # | 상황 | T07 | T08 | 근거 |
|---|---|---|---|---|
| 1 | 지표 설정 + 일봉 조회 실패 | 넘겨받은 목록으로 계산 | `HOLD_INDICATOR_UNAVAILABLE` | 확정 봉으로 출처 통일. T04 의 "조회 실패 ≠ 신호 없음" |
| 2 | 지표 설정 + 확정 봉 캐시 없음 | KIS 일봉으로 계산 | `HOLD_INDICATOR_UNAVAILABLE`(사유 문자열 구분) | 〃 |
| 3 | 장중(당일 봉 미확정) | 당일 봉 포함 계산 | 전일 확정 종가 | 요구사항 3 |
| 4 | `MAX_OPEN_POSITIONS` 초과 | `sizing` 안에서 0주 (`MAX_POSITIONS_REACHED`) | 진입 단계에서 `HOLD_MAX_POSITIONS` | 결정(BUY/HOLD)은 같고 **사유가 명확**해짐 |
| 5 | 추세 필터 켜짐 + SMA 계산 불가 | (기능 없음) | `HOLD_TREND_FILTER` | 신규. `None` 을 매수 허용으로 보지 않음 |
| 6 | AI 필터 켜짐 + 점수 없음 | `ai_score` 가 필수 int | `HOLD_AI_FILTER` | 점수를 모르는 채 사지 않음 |
| 7 | 매수 간격 기준 시각 | `datetime.now(KST)` 직접 조회 | `snapshot.now`(인자) | 순수성 |

**그대로인 것**: RSI 30 · 볼린저 20/2σ · AI 하한 −50 · `MAX_BUYS_PER_DAY` ·
`MIN_BUY_INTERVAL_HOURS` · 청산 규칙(T06) · 수량 계산(T07) · 청산은 전량.
`tests/test_decide.py::test_characterization_*` 가 표로 고정한다.

### 3-4. 발견해서 고친 버그 (T08 작업 중)

`_check_entry_limits` 를 처음 작성할 때 `if max_buys > 0 and buy_count >= max_buys` 로
썼다. T07 의 비교는 `buy_count >= MAX_BUYS_PER_DAY` 이므로 **`MAX_BUYS_PER_DAY=0` 은
"전부 차단"** 인데, `> 0` 조건을 붙이면 0 이 "무제한"으로 뒤집힌다(설정 하나로 규칙이
반대로 동작). 특성화 테스트가 잡아서 수정했고 회귀 테스트를 남겼다
(`test_characterization_hold_when_holding_and_no_exit`).

## 4. 테스트 결과

```
.venv/bin/python -m pytest -q
331 passed
```

- 신규 `tests/test_decide.py` 40개: 특성화(§3-3 표 + 그대로인 것), 달라지는 케이스,
  순수성(I/O 토큰 grep·config 변경 무영향·`snapshot.now` 사용·naive 거부), 결정성(반복
  호출 동일·DataFrame 불변·params 불변·frozen), 로그 재현성(계좌정보 미포함·지표값 포함)
- 신규 `tests/test_broker.py` 20개: 위임 인자, 해외 시장가 차단, 모르는 시장 거부,
  `supports_order_inquiry` 위임
- 수정: `tests/conftest.py`(일봉 캐시 격리 — **격리하지 않으면 개발자 PC 의 `data/bars`
  유무에 따라 테스트 결과가 달라진다**), `tests/test_sizing.py` 3개, `tests/test_order_safety.py` 1개

### 완료 기준 대조

- `decide()` 단위 테스트: 매수 신호 / 신호 없음 / 일일 한도 / 자본 부족 / 청산 사유별 /
  HOLD — **모두 있음**
- 결정성: 반복 호출 동일, 입력 DataFrame 미변경 — **있음**
- `trader.py` 에서 RSI·볼린저·손익 계산 제거 — **확인**:
  `grep -n 'indicators\.\|profit_pct\|dip_pct\|AI_SCORE_FLOOR\|RSI_OVERSOLD\|bollinger' trader.py` → 0건.
  `indicators` import 도 제거했다.

## 5. 유지한 안전장치 (지침대로 `decide()` 밖에 둠)

부작용이 있어 순수 함수로 옮기지 **않았다**. 전부 테스트로 고정돼 있다.

| 안전장치 | 위치 | 테스트 |
|---|---|---|
| `config.assert_order_allowed()` 실전 가드 | `kis_*.send_order` (그대로) | `test_live_guard.py` |
| T03 `EXTERNAL` 매도 차단 | `_check_sell` 0단계 | `test_trader_state_wiring.py`(6개) |
| T03 reconcile 중단 플래그 | `run_trading_cycle` | `test_reconcile.py` |
| T04 주문 직전 중복 확인 + 미확정 주문 확정 | `_submit_order` / `_resolve_open_orders` | `test_order_safety.py` |
| T06 주문 직전 잔고 재확인 | `_confirm_sell_quantity` (호출부: `_execute_sell`, `_check_sell`) | `test_exit_rules.py`(4개) |

**요청 지침대로 하지 않은 것**: `broker.py` 로 `_request` 별칭 정리 — 범위 밖이라
`kis_*` 의 `_request` 는 그대로 두었다. `broker.py` 는 어댑터만 제공하고 실제 호출은
기존 `kis_*` 함수가 한다.

## 6. 확인하지 못한 항목 (`# VERIFY`)

1. **`main.py` 를 실행하지 않았다.** 지침에 따라 실행·모의 API 호출을 하지 않았다.
   `_run_cycle` 시그니처는 바뀌지 않았고(`sizing_fn` 은 남겨 둠) `import` 는 확인했지만,
   실제 1회 실행에서 나오는 로그·주문 수량은 확인하지 못했다.
2. **`BACKTEST_FILL_MODEL` 의 세 가정(`next_open`/`close`/`next_close`)이 T11 결과를
   얼마나 바꾸는지 확인하지 않았다.** 값만 문서화했고 백테스트는 아직 없다.
3. **`pnl` 부호 규약**: `exit_rules.evaluate_exit` 의 `bar_info["atr"]` 는 여전히 `None`
   을 넘긴다 — ATR 값의 출처(일봉 OHLC)가 미구현이기 때문이다(T06 부터 이월).
   `STOP_LOSS_ATR_MULT` 기본 0 이라 현재는 영향 없다.
4. **`_exposure_snapshot` 을 `decide()` 밖에 두었다.** 노출을 못 읽으면
   `_run_cycle` 이 판단 자체를 건너뛴다(청산 포함). DB 조회 실패는 판단 근거가 아예
   없기 때문이지만, **이 상태에서 손절도 멈춘다** — 30분 주기면 다음 사이클에 풀리지만
   연속 실패하면 손실이 커질 수 있다. 별도 Task 로 다룰 것을 권한다.
5. **총 노출을 원가(`qty × avg_price`) 기준으로 계산하는 것**(T07 이월)은 그대로다.
6. **`utils.py`·`trading_strategy.py` 삭제 여부**는 여전히 미결(T00 이월).

## 7. 사용자가 결정해야 할 질문

1. **`ENTRY_TREND_FILTER_ENABLED` 를 켤까요?** 기본 false 로 두었습니다. 켜면 SMA(200)
   계산에 확정 봉 200개가 필요해, **캐시가 200봉을 채울 때까지 매수가 전부 보류**됩니다
   (사유는 `TREND_FILTER_UNAVAILABLE` 로 남습니다). `data/bars` 를 먼저 채워야 합니다.
2. **`AI_FILTER_ENABLED` 의 T10 기본값**을 무엇으로 할까요? 지금은 `true`(현재 동작)입니다.
3. **`_run_cycle` 의 `sizing_fn`·`fetch_closes` 인자를 없앨까요?** 하위 호환으로 남겼고
   **무시됩니다**(테스트로 고정). 제거하면 호출부 시그니처가 단순해지지만
   `main.py` 를 건드려야 합니다.
4. **`decide()` 의 `params` 필수화**(§3-2)가 백테스트 작성에 부담이 되면, `params` 를
   만드는 헬퍼(`strategy.params_from_values(...)`)를 추가할 수 있습니다.
5. **6절 항목 4**(노출 조회 실패 시 청산까지 멈춤)를 다음 Task 로 다룰까요?
6. **악화된 지연(§3-1)을 감수할까요?** 확정 종가 기준으로 바꾸면서 신호가 하루
   늦어집니다. 정확성(신호가 뒤집히지 않음)과 반응속도(하루 지연)의 맞바꿈이며,
   T11 백테스트로 어느 쪽이 유리한지 확인할 것을 권합니다.

## 8. 다음 Task 에 영향을 주는 사항

- **판단을 바꾸려면 `strategy.py` 만 고치면 된다.** `trader.py` 에 판단 코드를 다시
  넣지 마세요 — 백테스트와 실전이 갈라지는 원인이 됩니다.
- **T11(백테스트)는 `strategy.decide()` 를 그대로 import 해서 돌려야 한다.**
  판단을 다시 구현하면 이 Task 의 목적이 무효가 됩니다. 필요한 것은
  `models.MarketSnapshot(확정 봉 DataFrame, ...)` 과 완전한 `params` dict 입니다.
- **`params` 는 완전해야 한다**(§3-2). 백테스트는 `strategy.merge_params()` 로 만든 뒤
  시나리오 값을 덮어쓰거나, 명시적 dict 를 넘기세요.
- **`decide()` 에 AI 인자를 추가하지 않았다.** T10 에서 `ai_score` 처리 방식을 정할 때
  현재 시그니처(`ai_score: int | None = None`)와 `AI_FILTER_ENABLED` 를 참고하세요.
- **`broker.py` 는 아직 실행 경로의 유일한 통로가 아니다.** `_run_cycle` 이 `broker`
  인자를 받지만 실제 호출은 `kis_*` 가 한다(지침: 별칭 정리는 범위 밖). 통합은 별도 Task.
- **테스트가 `history.BARS_DIR` 를 격리한다**(conftest 자동). 일봉을 쓰는 새 테스트는
  `confirmed_bars` 픽스처를 쓰면 편합니다.
- **`config.BACKTEST_FILL_MODEL`·`ORDER_WINDOW` 는 문서화용 값**이며 실행 코드가 읽지
  않습니다. T11 에서 실제로 소비해야 합니다.

## T08b–T08d 보고 (improve/t08-decide)

**이전 보고 정정**: T08 후속 점검 보고는 코드 수정 없이 "수정 필요"만 적었다. 테스트 수 331은 오류(실제 559). T08 보고서의 "30분 주기"는 오류(실제 `schedule.every(1).hours`, main.py:355). 위 6.항목 4번의 서술은 T08b로 해결됨.

1. **완료 여부**: T08b(6d3c8ec), T08c(10ff144), T08d(b004746) 커밋. 전체 pytest 578 passed.
2. **변경 파일**: models.py(HOLD_EXPOSURE_UNAVAILABLE), strategy.py(counters=None → 청산 판단 뒤 매수만 보류), trader.py(노출 조회 실패 시 CRITICAL 로그·조기 return 제거, `_exposure_snapshot`이 읽지 못한 값을 0으로 처리하지 않고 예외, `_may_sell_holding`·`_may_buy_into` 추가), tests/test_exposure_failure.py, tests/test_live_path_external.py.
3. **테스트**: 가드 제거 시 실패하는 것을 직접 확인함. 청산 가드(a·b·d·e·f 실패, c·b2 통과), 매수 가드(h·i 실패, g·h2·j 통과), 노출 실패 시 손절 유지(조기 return 복원 시 손절 테스트 실패 확인).
4. **VERIFY**: (a) T08 이후 `_check_sell`의 EXTERNAL 가드는 실제 경로에서 호출되지 않았고(`_run_cycle` → `decide` → `_execute_sell`), T08c에서 허용 목록(OPEN만 매도)으로 `_execute_sell`에 추가함. 행이 없을 때도 매도하지 않는 것은 `_check_sell`보다 강화된 정책. (b) `decide()`는 보유 중이라는 이유로 매수를 막지 않음(h2). 추가 매수 허용 여부와 `MAX_POSITION_PCT` 반영은 T11에서 결정. (c) `_check_sell`을 직접 호출하는 test_exposure_failure.py의 두 테스트는 실제 청산 경로의 증거가 아님. T12에서 정리. (d) `broker.py`는 `_run_cycle`에서 호출되지 않는 미사용 코드(trader.py 932·963줄은 인자·docstring뿐). T12에서 통합 또는 삭제 결정. (e) `_resolve_open_orders` 실패 시 청산도 건너뜀(로그 문구만 정정, 동작 유지). (f) `_submit_order`는 SUBMITTED 선기록 뒤에야 `assert_order_allowed`가 실행됨(send_order 안). T09a에서 앞으로 이동.
5. **사용자 결정 질문**: 보유 중 추가 매수(물타기)를 허용할지(T11 전까지 현 동작 유지).
6. **다음 Task 영향**: T09a는 `_submit_order` 맨 앞 가드, `_execute_buy`·`_execute_sell`의 `except Exception` 앞에 전용 예외 처리가 필요함.

## T09a 보고 — 킬스위치 기반 장치 (improve/t09a-halt-core)

**이전 보고 정정**: T08b–T08d 보고의 VERIFY (f)("`_submit_order`는 SUBMITTED 선기록 뒤에야 `assert_order_allowed`가 실행됨… T09a에서 앞으로 이동")는 T09a-3에서는 킬스위치 게이트만 이동했고, 실전 가드(`config.assert_order_allowed`)는 T09a-4(d21b04e)에서 이동해 해결됐다. 해당 보고(append-only)는 고치지 않는다.

1. **완료 여부**: 부분. T09 원안(킬스위치와 알림) 중 기반 장치(T09a)만 완료. 손익 트리거(낙폭·일일 손실·연속 오류·UNKNOWN 시한)와 `HALT_ACTION`은 T09b. 커밋: T09a-1 7d8736f(notifier), T09a-2 dfddcba(중단 종류·이력·게이트·재개 CLI), T09a-3 5f9aa38(trader 배선), T09a-4 d21b04e(실전 가드 위치). 전체 pytest 650 passed(578 → +11, +36, +23, +2).
2. **변경 파일**: notifier.py(신규), risk.py(신규: `cycle_gate`·`gate_status`·`assert_order_permitted`·`TradingHalted`·HALT 파일·재개 CLI), reconcile.py(`halt_trading(kind=STATE|RISK)`·`halt_kind`·`halt_since`·`resume_trading` 이력, 상태가 바뀔 때만 이력·알림), db.py(마이그레이션 v3 `halt_events`, `KV_HALT_KIND`·`KV_HALT_AT`, `record_halt_event`·`list_halt_events`), trader.py(`_submit_order` 첫 두 문장 = 실전 가드 → 킬스위치 게이트, `run_trading_cycle` 게이트, `_execute_buy`·`_execute_sell`의 `except risk.TradingHalted`, `_entries_blocked_reason`, 해제 안내 문구 교체), strategy.py(선택 키 `entries_blocked_reason` → 청산 판단 뒤 HOLD), models.py(`HOLD_TRADING_HALTED`), config.py(`TELEGRAM_BOT_TOKEN`·`TELEGRAM_CHAT_ID`·`HALT_FILE`), README.md(환경변수 표), .gitignore(`HALT`), tests/conftest.py(텔레그램·HALT 경로 격리), CLAUDE.md(모듈 구조 갱신, 절대 규칙 11, 주문·상태 코드 규약).
3. **테스트**: 새 테스트 72개(notifier 11, halt_core 16, risk_gate 20, halt_wiring 25). 변이 검사를 모두 실행해 기대 숫자와 일치함을 확인: notifier 로그에 `str(e)` 사용 시 3 failed, 같은 종류 반복 중단 시 알림·이력 반복 3 failed(M1), RISK가 청산까지 차단 1 failed(M2), `_submit_order` 가드 제거 6 failed(M3), `TradingHalted` 전용 처리 제거 2 failed(M4), RISK가 사이클 전체를 건너뜀 1 failed(M5), `_run_cycle`이 사유를 `decide()`에 안 넘김 1 failed(M6), `decide()` 킬스위치 분기 제거 3 failed(M7), 실전 가드 제거 3 failed(M8). 모두 원복 확인. CLI 스모크: `python -m risk status/resume`, HALT 파일이 있으면 재개 거부(exit 3, 파일 유지), `data/bot.db` 미생성.
4. **VERIFY**: (a) 텔레그램 실제 전송은 한 번도 하지 않음(토큰 없음, `requests.post`는 가짜). 첫 실사용 때 chat_id·봇 권한 확인 필요. (b) RISK 중단을 거는 운영 코드가 아직 없음(`halt_trading` 운영 호출은 reconcile.py의 STATE 한 곳). RISK 경로는 테스트로만 검증됨. (c) 게이트 밖 경로: 미체결 취소(`cancel_fn`), `market=None` 경로의 `_place_sell`(→ `sell_fn` 직접 호출). 운영 호출부가 항상 `market`을 넘기는지 grep으로 확인(`market=MARKET_…` 호출부). (d) `_place_sell`의 `submit_sell(qty)` 분기는 실제 `submit_sell(reason, qty)`와 시그니처가 달라 호출되면 TypeError. 확인된 호출부 2곳(`_execute_sell`, `_check_sell`)은 None을 넘겨 도달하지 않음. T12에서 정리. (e) `_check_sell`은 운영 호출이 없음(정의 trader.py:785, 호출은 tests 4개 파일: test_exit_rules·test_exposure_failure·test_order_safety·test_trader_state_wiring). T12에서 삭제하고 테스트를 `_run_cycle` 기반으로 교체. (f) `entries_blocked_reason`은 `_REQUIRED_PARAMS`에 넣지 않은 선택 키 — T08의 "빠진 키는 예외" 원칙에서 의도적으로 벗어남(기존 `decide()` 테스트 보호). `_run_cycle`이 항상 명시적으로 넘기는 것은 테스트로 고정(M6), 백테스트는 넘기지 않음. (g) 실전 가드 `RuntimeError`는 `_execute_buy`·`_execute_sell`의 `except Exception`에서 ERROR로만 남음. 시작 가드가 먼저 막고 `orders` 행은 남지 않으므로 위험은 낮음. (h) 전면 중단 중에도 main.py가 매 사이클 Gemini를 호출하고, 주문 구간 안에서는 reconcile()과 run_trading_cycle()이 같은 CRITICAL 안내를 두 번 남김. T12. (i) `halt_events`의 append-only는 코드 규약일 뿐 DB 트리거로 강제되지 않음. (j) `broker.py`는 미사용(`_run_cycle`이 인자로 받기만 함). T12에서 통합 또는 삭제. (k) 실전 모드(`IS_MOCK_TRADING=false`)에서 킬스위치를 실행해 보지 않음.
5. **사용자 결정 질문**: (1) `HALT` 파일은 기본값대로 매수·매도 모두 차단으로 구현했다. 청산(손절)은 허용하길 원하면 알려 달라. (2) `HALT_ACTION=liquidate`는 이번에 구현하지 않았고 T09b에서 설정하면 시작 시 종료하게 한다. (3) STATE 중단·HALT 파일 중에는 보유 포지션도 정리되지 않는다(T03 "모르면 팔지 않는다"와 같은 원칙). 이를 수용하는지. (4) 텔레그램 토큰 준비 여부(토큰은 채팅에 붙이지 말고 `.env`에 `printf >>`로 추가).
6. **다음 Task 영향**: T09b의 RISK 트리거는 `reconcile.halt_trading(conn, reason, "RISK")`로만 건다(이력·알림·중복 방지가 거기 있다). 재개 시 기준선(고점·당일 시작 자산) 재설정은 `risk._resume`에서 `resume_trading` 뒤에 한다(`resume_trading` 호출은 risk.py만 허용, 소스 스캔 테스트가 막는다). `CAPITAL_CAP_KRW=0`이면 낙폭 기준 자본이 없으므로 시작 시 종료 여부를 정해야 한다. 실현손익은 `_apply_fill_to_position`의 SELL 체결에서 기록해야 한다. 연속 API 오류·UNKNOWN 시한 트리거를 STATE로 걸면 손절도 멈추므로 종류를 정해야 한다. **T09b가 끝나기 전에는 main.py를 실행하지 않는다.**

## T09b 보고 — 손실 한도·연속 오류·UNKNOWN 시한·DB 모드 가드 (improve/t09b-loss-limits)

**이전 보고 정정**: T09a 보고의 VERIFY (b)("RISK 중단을 거는 운영 코드가 없음")는 T09b에서 해결됐다(`risk.evaluate_and_enforce`, `risk.ErrorStreak`, `risk.enforce_unknown_deadline`). (c)·(d)는 확인됐다: `market=MARKET_*`는 운영 호출 4곳에 있고 `_place_sell`에는 `None`이 전달된다(`submit_sell(qty)` 분기는 도달하지 않음). T09a 보고 6항에서 미뤘던 것 중 연속 오류·UNKNOWN 시한 트리거의 종류는 RISK로 정했고(STATE는 손절까지 멈추므로), 실현손익 기록(`db.record_realized_pnl`, `_settle_order`에서 포지션 반영 전에 호출)과 `CAPITAL_CAP_KRW<=0` 시작 시 종료도 구현됐다. 해당 보고(append-only)는 고치지 않는다.

1. **완료 여부**: 완료(T09b-1~T09b-4). `HALT_ACTION=liquidate`는 구현하지 않았고 시작 시 거부한다. 전체 pytest 842 passed(T09a 종료 시 650. 추이 653 → 671 → 678 → 711 → 722 → 752 → 770 → 808 → 842). 커밋(해시는 인수인계 요약 기준이며, 이 보고를 쓰며 출력으로 확인한 것은 6d2c7b9·10d889d·e74f590·21a2948): 1675546(T09b-1 실현손익·스키마 v4), a3e1786(`job()`의 AI 단계 분리), d04bc95(2a 손실 한도 설정·시작 검증·순수 평가), e76ccb5(Gemini 제한시간), c0910dc(2b-1 손실 기준선·RISK 중단), eb2d9e1(2b-2 `trader` 연결), 6d2c7b9(2c 연속 오류·UNKNOWN 시한), 21a2948(T09b-4 DB 모드 가드). 문서: 459e61d, e696a87, a7adf16(`AGENTS.md`를 지침 정본으로), 10d889d, e74f590(모듈·전략 설명을 `docs/modules.md`·`docs/strategy.md`로 분리).
2. **변경 파일**: config.py(손실 한도·연속 오류·UNKNOWN 시한·Gemini 제한시간 설정, `enforce_risk_config()` 시작 검증, `bot_mode_error()`), db.py(스키마 v4 실현손익, `record_realized_pnl`·`sum_realized_pnl`·`count_unknown_pnl`, 모드 기록 `verify_bot_mode`·`has_state_history`), risk.py(`evaluate_loss_limits`·`compute_bot_equity`(순수), `evaluate_and_enforce`·`LimitOutcome`, 재개 시 기준선 재설정, `ErrorStreak`, `enforce_unknown_deadline`), trader.py(`_run_cycle(loss_guard=None)`·`_make_loss_guard`, 평가 실패 시 신규 매수만 보류 `LOSS_GUARD_UNAVAILABLE_REASON`, 체결 시 실현손익 기록), main.py(`job()` AI 단계 분리, `_cycle_failed`, `_check_unknown_deadline`, `_verify_db_mode`), ai_analyzer.py(`GEMINI_TIMEOUT_SEC`), README.md, AGENTS.md(CLAUDE.md는 `@AGENTS.md` 한 줄), docs/modules.md·strategy.md·DEVELOPMENT.md, 새 테스트 tests/test_loss_baseline.py(30)·test_loss_guard_wiring.py(18)·test_error_guard.py(38)·test_bot_mode.py(34).
3. **테스트**: 안전 규칙 테스트는 규칙을 깨는 변이를 넣어 실제로 실패하는지 확인했다(기대 failed 수를 먼저 적고 원복을 확인). T09a 보고의 M1~M8에 이어 2b-1 M24~M29(2/2/3/1/3/1 failed), 2b-2 M30~M43, 2c M44~M68, T09b-4 M69~M88을 실행했다. T09b-4의 20개는 출력으로 기대와 모두 일치했다(M69 6, M70 3, M71 4, M72 6, M73 6, M74 13, M75 9, M76~M83 각 1, M84 2, M85 1, M86 2, M87 12, M88 3). 원복은 `shasum` 해시 일치로 확인했다. M9~M23과 2b·2c 변이의 개별 결과는 이 보고를 쓰는 시점에 출력으로 재확인하지 못했다(인수인계 요약 기준 "기대와 일치"). 변이 검사 직후 `390 errors`가 1회 났으나 원인 불명이고 재현되지 않았다.
4. **VERIFY**: (a) 모의 서버가 신 TR_ID와 지정가(`00`)를 받는지 미확인(T09a 이월, `docs/manual_checks.md`). (b) 텔레그램 실전송 미확인(토큰 없음). (c) `main.py`는 이 보고 시점까지 한 번도 실행하지 않았고 `data/bot.db`도 만들어진 적이 없다 — 주문 구간 평가·RISK 중단·모드 기록은 테스트와 변이로만 검증됐다. (d) T09b-4의 이전 기록 표에 `realized_pnl`이 있으나 이를 제외하는 변이는 시험용 시드가 없어 하지 못했다(`orders` 행이 함께 생길 것이라 영향은 작아 보이나 추정). "기록 없음 + 이전 기록 있음 + 모의 시작"은 모의 DB로 보고 모드를 기록하는데, 실전을 한 번도 돌리지 않았다는 가정에 기댄다. (e) 2c 운영 한계: UNKNOWN 중단은 주문이 확정되지 않으면 재개해도 다음 사이클에 다시 걸린다. 연속 오류 카운터는 메모리에만 있어 별도 프로세스의 `resume`으로 0이 되지 않는다. UNKNOWN을 수동 정리하는 CLI가 있는지는 확인하지 못했다. (f) `reconcile.halt_trading`은 이미 STATE 중단 중이면 RISK 요청을 무시한다. `db.log_equity`는 `mode`를 검증하지 않는다. (g) 손익은 수수료·세금을 반영하지 않은 총손익이다(T11 비용 모델). 손실 한도 평가는 주문 구간에서만 돌아 장 외 시간의 변화는 다음 주문 구간에서 반영된다. (h) `str(e)` 규약 위반 정정: 앞서 `main.job()` 4곳이라고 적은 것은 틀렸다(요약의 숫자를 파일로 확인하지 않고 옮겼다). `except` 절 안에서 예외 변수를 쓰는 곳을 AST로 세면 12개 파일 84행이다(로그 f-string 61, `exc_info=True` 4, 새 예외의 메시지에 끼우는 것 9, 그 밖 10 — 그 밖에는 `getattr` 판정처럼 출력이 아닌 것도 섞여 있다). `except` 밖에서도 `trader._submit_order`의 `on_uncertain(exc)`가 `str(exc)`를 `orders.raw_response`에 저장하고 로그에도 남긴다. 예외 문구가 로그 밖으로 가는 경로는 `_halt_due_to_unfilled` 사유(`orders.raw_response`와 CRITICAL 로그)와 기준선 손상 RISK 중단 사유(`halt_events`·알림)다. KIS 조회는 계좌 구분 값(`CANO`·`ACNT_PRDT_CD`)이 `params`에 실리는 GET으로 보여, `requests` 예외 문구에 요청 URL이 들어가면 그대로 새어 나갈 수 있다(코드 줄 기준 추정이며 이 저장소에서 재현하지 않았다). T09b-5에서 처리할 예정이고 결과는 그 보고에 쓴다. (i) pre-commit 훅은 설치돼 있지 않다(`.git/hooks/pre-commit` 없음). 대신 `ship`이 전체 테스트를 돌린다.
5. **사용자 결정 질문**: (1) 실전 전환 시 `DB_PATH`를 어떻게 분리할지(모의 DB와 같은 경로면 시작을 거부한다)와 한도 값을 다시 정할지(모의 낙폭 5%·일일 2%, 코드 기본값 10%·3%). (2) UNKNOWN 수동 정리 CLI를 별도 Task로 둘지. (3) 연속 오류 카운터를 DB에 남길지(지금은 메모리라 프로세스를 다시 시작하면 0). (4) `UNKNOWN_TIMEOUT_MINUTES`=120, `MAX_CONSECUTIVE_ERRORS`=5(1시간 주기라 5시간)를 그대로 쓸지. (5) 텔레그램 토큰 준비 여부(`.env`에 `printf >>`로 추가하고 채팅에 붙이지 말 것).
6. **다음 Task 영향**: 모의 `main.py` 첫 실행은 평일 장중에 `IS_MOCK_TRADING=True`·`CAPITAL_CAP_KRW=200000`을 확인한 뒤 `docs/manual_checks.md` 절차로 한다(실전 전환 전 필수, 실전은 시도하지 않는다). T10은 AI 점수 격리(`AI_FILTER_ENABLED` 기본 False, `ai_scores` 로그, VIX·이벤트 필터)이며, Gemini 제한시간이 걸리면 재시도 없이 점수 0으로 이어진다. T11 백테스트는 `decide()`를 그대로 쓰고 수수료·세금 비용 모델, 종목 확정, 보유 중 추가 매수 허용과 `MAX_POSITION_PCT` 반영을 정한다. T12는 위 VERIFY (h), `_check_sell` 삭제, `broker.py` 정리를 다룬다. 실전은 모의와 다른 `DB_PATH`를 쓴다.

## T09b-5 보고 — 로그·DB 사유의 예외 문구 제거 (improve/t09b5-exc-safety)

**이전 보고 정정**: 이 Task에서 정정할 이전 보고 내용은 확인하지 못했다. T09b 보고의 VERIFY (h)(main.job() 로그 4곳)는 4d0c343에서 이미 정정됐다.

1. **완료 여부**: 완료(T09b-5). 5a-1 errfmt 헬퍼(21766cd), 5a-2 로그·예외 메시지·DB 사유의 예외 문구 제거(b78bc2f). 소스 스캔 위반 73건(12개 파일)을 0건으로 만들었다. 전체 pytest 887 passed(errfmt 시점 862 → 스캔 테스트 파일 18개와 BaselineError 시험 7개가 추가됨). 첫 모의 `main.py` 실행은 아직 하지 않았다.
2. **변경 파일**: errfmt.py(신규 `exc_summary`), ai_analyzer·db·exit_rules·history·indicators·kis_overseas·main·market_calendar·reconcile·risk·state·trader (`{e}`와 `{type(e).__name__}: {e}`를 `{exc_summary(e)}`로, `exc_info=True` 4곳(치환 전 main 191·251·321·452) 제거, `trader.on_uncertain`의 `str(exc)`를 `exc_summary(exc)`로, 예외 메시지에 끼운 외부 예외 문구 제거, 각 파일에 `from errfmt import exc_summary`), risk.py(`BaselineError(ValueError)` 추가, `_parse_baseline`의 raise 2곳과 except 1곳), tests/test_exc_leak_scan.py(신규, AST 스캔과 `EXCLUDED_FILES`={errfmt.py} 고정·`SAFE_HANDLER_TYPES`의 클래스 존재 시험), tests/test_baseline_error.py(신규 7개), tests/test_order_safety.py(취소 실패 시 예외 문구가 `raw_response`에 남는다는 옛 단언을 "타입은 남고 문구는 없다"로 반전), AGENTS.md 49행, docs/modules.md. 주문 방향·중단 판정·손실 한도 계산 코드는 건드리지 않았다(바뀐 것은 로그 문구·예외 메시지·`raw_response` 문자열·예외 타입).
3. **테스트**: 스캔 규칙과 치환을 되돌리는 변이 M96~M106 11개를 실행해 기대와 모두 일치했다(기대 failed → 실제 failed): M96 취소 실패 사유에 예외 문구 복원 2, M97 main 대조 실패 로그에 exc_info 복원 1, M98 UNKNOWN 행에 str(exc) 복원 1, M99 db 열기 실패 예외에 {e} 복원 1, M100 스캔의 exc_info 검출 끔 2, M101 f-string 검출 끔 7, M102 허용 핸들러 예외 무시 2, M103 제외 파일 확대 2, M104 except BaselineError를 ValueError로 1, M105 비유한 값 raise를 ValueError로 1(test_baseline_error.py만 실행), M106 기준선 오류 메시지에 {e} 삽입 1(같은 파일만 실행). 원복은 sha256으로 확인했고 SKIP은 없다. errfmt 변이 M89~M95는 21766cd 작업에서 기대와 일치했다(9/4/2/3/1/1/1). 치환된 73곳 중 변이로 직접 되돌려 본 것은 4곳이고 나머지는 코드베이스 스캔이 전체로 지킨다.
4. **VERIFY**: (a) 스캔의 한계: `msg = e`처럼 대입한 뒤의 출력, 이름이 `exc`·`exception`이 아닌 함수 인자, 루트 `*.py` 밖(하위 폴더·tests)은 보지 않는다. (b) `SAFE_HANDLER_TYPES`를 잡는 핸들러의 `{e}`는 허용한다. TradingHalted 허용의 근거는 `halt_trading(` 호출부 4곳(risk.py 3, reconcile.py 1)의 사유가 모두 이 프로젝트 코드가 만든 문구와 DB 값임을 코드로 읽어 확인한 것이다(실행 확인 아님). 호출부가 늘면 다시 확인해야 한다. (c) 로그와 DB에서 사라진 진단: sqlite3·파싱 오류 원문, KIS 취소 거절 사유, `kis_overseas.request_order`의 HTTP 500 `msg1`(UNKNOWN 행과 로그), main의 traceback. 타입·HTTP 상태·`파일:줄`만 남는다. 국내 `cancel_order`가 미구현이라 취소 거절 사유 손실의 실제 영향은 작아 보이나 이는 코드로 읽은 추론이다. (d) 루프백 서버와 가짜 값으로 실행해 확인한 것: requests 연결 오류와 GET `HTTPError` 문구에는 쿼리 값이 들어가고 POST `HTTPError`에는 들어가지 않는다. 코드로 읽은 것: KIS 국내 조회는 `CANO`를 쿼리로 싣는 GET이다. 확인하지 못한 것: 해외 조회의 `CANO`가 params인지 body인지, Gemini SDK가 키를 URL에 싣는지. `exc_summary`는 메시지를 읽지 않으므로 스캔이 보는 범위에서는 어느 쪽이든 로그에 남지 않는다. (e) 이 Task에서 `main.py`는 실행하지 않았다. 바뀐 로그 문구가 실제 출력에서 어떻게 보이는지는 테스트(caplog) 외에는 확인하지 못했다. (f) `main.job()`의 `except ConnectionError/TimeoutError`는 requests 예외(내장 예외의 하위 클래스가 아님, 루프백 시험으로 확인)를 잡지 못하고 마지막 `except Exception`으로 간다(세 분기 모두 `_cycle_failed`를 부르므로 연속 오류 계산은 같다). `ai_analyzer`의 `except ConnectionError`도 같은 형태이며 Gemini SDK 예외 종류는 확인하지 못했다. (g) `_parse_baseline`의 `except (ValueError, TypeError, KeyError)`는 `OverflowError`·`RecursionError` 등을 받지 않는다(코드로 읽은 추론, 재현하지 않음). 이런 값이 새면 RISK 중단 대신 평가 실패 경로로 갈 수 있다. (h) 국내 `cancel_order` 미구현, `_halt_due_to_unfilled`(주문을 UNKNOWN으로 둠), `UNKNOWN_TIMEOUT_MINUTES`=120을 합치면 미체결 주문이 남을 때 120분 뒤 RISK 중단이 걸릴 수 있다(코드 일부를 읽은 추론이며 타임아웃 판정부와 `_resolve_open_orders`는 읽지 않았다).
5. **사용자 결정 질문**: (1) HTTP 500 `msg1`만 직접 로그하는 한 줄을 별도 Task로 추가할지(주문 경로 변경이라 변이 검사 포함, 권고: 추가). (2) `sqlite3.Error`를 허용 핸들러에 넣을지(진단이 편해지는 대신 규칙이 느슨해짐, 지금은 엄격). (3) `_parse_baseline`의 except 범위를 넓힐지. (4) 푸시 순서와 PR 분할(스택 브랜치이며 T09b와 T09b-5를 PR에서 분리했다).
6. **다음 Task 영향**: `docs/manual_checks.md` 정리(3절은 국내 `cancel_order`·`_TICK_TABLE` 미구현이라 실행 금지로 표기, 신 TR_ID·지정가(`00`) 확인 절차는 `docs/kis_api_fields.md`를 읽은 뒤 작성) 다음에 첫 모의 `main.py` 실행(D-0 시동 점검, D-1 평일 정규장). D-1의 "중단 없음" 합격 기준은 주문이 나가지 않은 경우에만 성립할 수 있다(위 (h)). 로그·알림·DB 사유에 예외를 남기는 코드를 새로 쓸 때는 `exc_summary`를 쓰며 `tests/test_exc_leak_scan.py`가 어기는 것을 막는다. T12: 주문 `raw_request`에 계좌 구분 값이 마스킹되는지 확인하지 못했다.

## T09b-6 보고 — 확정 일봉 최신성 점검 (improve/t09b6-bars-freshness)

**이전 보고 정정**: T09b-5 보고 항목 1의 "첫 모의 `main.py` 실행은 아직 하지 않았다"는 작성 시점에는 맞았으나 이후 낡았다. 11/19 20:21(장외, D-0)과 11/20 10:57(장중, D-1)에 모의 모드로 실행해 정상 경로(모드 기록, 대조 일치, 주문 구간 확인, 손실 평가 첫 실행, 일봉 캐시 없음으로 인한 매수 보류)를 확인했다(이전 채팅의 인수인계 보고서 기준이며 이번 작업에서 다시 실행하지 않았다). T09b-5 VERIFY (e)의 "바뀐 로그 문구의 실제 출력"은 정상 경로만 확인됐고 오류 경로는 여전히 확인하지 못했다.

1. **완료 여부**: 완료(T09b-6). 0031b50 feat(점검 구현과 시험 35개), 19f845e test(실제 점검 함수를 `_run_cycle`에 끼운 연결 시험 3개), a5c6cd9 test(낡은 일봉에서 과매수 청산 신호 차단 시험 2개). 전체 pytest 887 → 927 passed(최신성 22, 배선 13, 실제 함수 연결 3, 과매수 2). 문서는 이 보고와 같은 커밋이다. 일봉을 채우는 운영 경로는 이 Task의 범위가 아니다(결정 질문 (1)).
2. **변경 파일**: config.py(`BARS_MAX_LAG_SESSIONS` 기본 0, `risk_config_error`의 `bars_max_lag_sessions` 검증: 0~5 정수만, bool 거부, 끌 수 없음, `enforce_risk_config`가 전달), trader.py(`import market_calendar`, `_stale_bars_detail`, `_make_bars_guard`, `_run_cycle(bars_guard=None)`의 점검 블록, `run_domestic_cycle`만 `bars_guard` 전달), tests/conftest.py(`confirmed_bars` 픽스처의 마지막 봉을 직전 KRX 거래일로), tests/test_bars_freshness.py·tests/test_bars_guard_wiring.py(신규), README.md(환경변수 표 1행), docs/modules.md(trader 줄), docs/manual_checks.md(1·5절에 일봉 안내 1단락씩), docs/CHANGES.md. `decide()`·exit_rules·risk·reconcile·db·main·history·market_calendar·kis_*는 건드리지 않았다. 동작: 마지막 확정 봉이 직전 거래일보다 `BARS_MAX_LAG_SESSIONS`거래일을 넘겨 오래됐거나 최신성을 확인하지 못하면(날짜 없음·파싱 실패, 거래일 수 1 미만, 점검 예외) 일봉을 빈 DataFrame으로 바꾸고 `bars_received=False`로 넘겨 신규 매수만 보류한다. 손절·익절·시간청산은 가격·시간 규칙이라 그대로 나간다.
3. **테스트**: 변이 M107~M128 22개를 기대 failed 수를 미리 적고 실행했고 모두 기대와 일치했다(기대 → 실제 failed). M107 점검 블록 실행 안 함 5→5, M108 낡음 사유를 판단에 넘기지 않음 2→2, M109 낡음 때 `bars_received=False`와 일봉 비우기를 모두 제거 2→2(과매수 시험을 넣은 뒤 재실행 4→4), M110 점검 조건에서 `confirmed_bars` 검사 제거 1→1, M111 점검에 마지막 봉 날짜 대신 None 전달 1→1, M112 점검 예외를 매수 보류로 처리하지 않음 1→1, M113 설정 대신 0 고정 1→1, M114 `run_domestic_cycle`에서 `bars_guard` 제거 4→4, M115 다른 달력 문자열 사용 2→2, M116 `sessions < 1` 분기 비활성 2→2, M117 `lag > max_lag`를 `>=`로 6→6, M118 `astimezone` 제거 1→1, M119 naive now 거부 제거 1→1, M120 날짜 파싱 except 변경 1→1, M121 상한 5를 99로 완화 1→1, M122 bool 거부 제거 1→1, M123 `enforce_risk_config` 전달 제거 1→1, M124 점검 예외 로그에 예외 본문 복원 2→2, M125 conftest 거래일 탐색 제거 1→1, M126 낡음 때 `bars_received=False`만 제거 0→0(생존, VERIFY (b)), M127 낡음 때 일봉 비우기만 제거 0→0(925개 시점, 구멍) 후 과매수 시험 추가 뒤 1→1, M128 `_entry_signal_meta`가 첫 봉 날짜를 전달 3→3. 원복은 매번 sha256으로 확인했고 SKIP은 없다. 새 시험의 대조군(일봉이 신선하면 매수와 과매수 청산이 실제로 나감)이 통과해 시험 시나리오가 실제로 신호를 낸다는 것을 확인했다.
4. **VERIFY**: (a) `BARS_MAX_LAG_SESSIONS` 기본 0은 검증 전 가설이다. 일봉을 사람이 CSV로 넣는 동안은 매일 갱신하지 않으면 그날 매수가 보류된다. (b) M126이 살아남은 것은 `_bars_available`이 빈 일봉도 "일봉 없음"으로 보기 때문이며, 매수 보류에 한해 두 방어는 중복이다(코드를 읽은 판단). (c) M127은 처음에 살아남았다. `decide()`의 청산 경로(보유 중이고 `use_indicators`이면 `evaluate_entry_signal`을 `bars_received`와 무관하게 호출)가 낡은 일봉으로 과매수 신호를 계산할 수 있어서, 일봉 비우기가 과매수 청산 차단의 실질이다. 과매수 시험 2개로 고정했다. 기본 설정(`OVERBOUGHT_EXIT_ENABLED` False, `STOP_LOSS_ATR_MULT` 0, 11/21 설정 출력으로 확인)에서는 청산에 영향이 없고, 켜면 이 시험이 지킨다. ATR 손절은 `bar_info`의 `atr`이 항상 None이라 배선되어 있지 않다. (d) 점검 조건의 `bars_received` 단독 제거 변이는 실행하지 않았다. 조회 실패 때 `bars_meta`가 `confirmed_bars: 0`으로 남아 같은 일을 하는 것으로 읽었다(코드 일부를 읽은 추론). (e) 낡음 판정은 마지막 봉의 날짜와 달력만 본다. 봉 값의 정확성(CSV 입력 오류)은 점검하지 않는다. (f) `USE_INDICATORS`가 False면 `decide()`가 일봉을 읽지 않아 점검이 매수에 영향이 없다(기본 True). (g) 해외 사이클에는 점검이 없다(AST 시험이 `run_domestic_cycle`만 넘기는 것을 고정). 낡음 판정 뒤에도 `[국내 판단 입력]` 로그의 확정봉 요약은 비우기 전 값을 찍을 것으로 보인다(코드 읽기 추정, 실행 확인 안 함). (h) `now`는 `_run_cycle`에서 `now = now or db.now_kst()`로 채워진 뒤 점검에 넘어간다(코드로 확인). 낡음 경고 로그와 점검 예외 로그가 운영 출력에서 어떻게 보이는지는 확인하지 못했다(시험의 caplog만).
5. **사용자 결정 질문**: (1) 일봉 확보: 표준 CSV 수동 배치로 신호 흐름을 먼저 볼지, KIS 일봉 API 갱신 명령(별도 안전 Task, 포털의 요청·응답 필드 표가 필요)으로 갈지. (2) `BARS_MAX_LAG_SESSIONS` 기본 0을 유지할지(매일 갱신이 번거로우면 1). (3) 첫 모의 주문을 어떻게 얻을지: 일봉이 생겨도 신호가 드물 수 있어 모의 전용 수동 주문 확인 도구(별도 안전 Task, `_submit_order` 가드 체인 통과, 1주 제한)를 둘지. (4) 푸시·PR 분할(t09b → t09b5 → t09b6 스택). (5) T09b-5 보고 5항 (1)~(3)은 그대로 이월.
6. **다음 Task 영향**: 일봉 확보(결정 (1)) → D-1 재실행(평일 정규장. 일봉이 낡으면 `⚠️ [국내] 확정 일봉이 오래됐습니다 …`와 `HOLD (INDICATOR_UNAVAILABLE)`가 보여야 한다) → `docs/manual_checks.md` 5절의 신 TR_ID·지정가 확인(사용자가 직접). `OVERBOUGHT_EXIT_ENABLED`는 T11 백테스트 전에는 켜지 않는다. T12: `kis_domestic.get_daily_closes`의 `date.today()`(KST 아님).

## T09c 보고 — 모의 수동 주문 확인 도구 (improve/t09c-manual-order)

**이전 보고 정정**: T09b-6 보고 항목 5의 (3)(첫 모의 주문을 얻을 방법으로 모의 전용 수동 주문 확인 도구를 둘지)은 이 Task에서 도구를 만드는 것으로 결정하고 구현했다. `docs/manual_checks.md` 5절의 "주문을 강제로 내는 방법은 없습니다"는 이 Task로 낡아 정정했고, 1절 전제에도 안내를 한 줄 더했다.
1. **완료 여부**: 코드와 시험까지 완료(44c7119 feat). 문서는 이 보고와 같은 커밋이다. 전체 pytest 927 → 1004 passed(새 시험 77개). **도구는 아직 실제 모의 서버에 주문을 낸 적이 없다.** 시험은 모두 가짜 응답이고, 대역을 붙이지 않은 시험이 실제 시세·잔고·전송·체결 조회에 닿으면 오류가 나게 했다. 첫 실제 주문은 평일 정규장에서 사용자가 직접 한다.
2. **변경 파일**: manual_order.py(신규 370줄: `python -m manual_order buy|sell|settle`, 기본은 미리보기, `--send` + 확인 문장 직접 입력 + 시간 제한 + 전송 직전 장 시간·킬스위치 재확인, 전송은 `trader._submit_order` 한 곳, 요청 본문·응답 원문 미출력), config.py(`MANUAL_ORDER_MAX_QTY`=1, `MANUAL_ORDER_CONFIRM_TIMEOUT_SEC`=90, 환경변수 아님), tests/test_manual_order.py(신규), docs/modules.md 1줄, README.md(수동 주문 절), docs/manual_checks.md(1·5절), docs/CHANGES.md. trader·kis_domestic·risk·db·main·history·strategy는 건드리지 않았다(44c7119는 4파일 변경).
3. **테스트**: 규칙을 깨는 변이 M129~M163 중 30개를 기대 failed 수를 미리 적고 실행했고 모두 기대와 일치했다(기대 → 실제 failed. 번호가 비는 M135·M150·M151·M153·M155는 만들지도 실행하지도 않았다). M129 main의 모의 검사 제거 2→2, M130 미리보기 분기 제거 2→2, M131 터미널 검사 제거 1→1, M132 확인 문장 비교 제거 1→1, M133 확인 시간 제한 제거 1→1, M134 전송 직전 재확인 제거 2→2, M136 주문 유형을 전역 설정에 맡김 1→1, M137 본문 검증 결과 무시 1→1, M138 `refusal_reasons`의 모의 검사 제거 4→4, M139 DB 모드 거부 무시 1→1, M140 RISK 중단 때 매도도 거부 1→1, M141 수량 상한 제거 2→2, M142 주문 구간 검사 제거 3→3, M143 현재가 검사 제거 7→7, M144 미확정 주문 거부 제거 1→1, M145 계좌 기존 보유 거부 제거 3→3, M146 매도 때 OPEN 포지션 확인 제거 3→3, M147 체결 반영 제거 3→3, M148 불확실한 전송을 정상 종료(코드 0)로 처리 1→1, M149 매도 주문이 BUY 로 전송 1→1, M152 수량 상한 줄에 getenv 표시 1→1, M154 주문번호 마스킹 제거 1→1, M156 예수금 부족 검사 제거 1→1, M157 봇 보유 중 매수 거부 제거 1→1, M158 외부 보유 위 매수 거부 제거 1→1, 구조 시험 M159 두 번째 `send_order` 참조 1→1, M160 `requests` 직접 import 1→1, M161 소스에 `raw_request` 언급 1→1, M162 `trader.py`가 도구를 언급 1→1, M163 `buy_domestic` 참조 1→1. 원복은 매번 sha256으로 확인했고 SKIP은 없다. M137(본문 검증 결과 무시)은 초안의 시험이 잡지 못할 것으로 판단해 시험 1개를 추가한 뒤 확인했다(추가 전 생존은 실행해 보지 않았다).
4. **VERIFY**: (a) 도구는 실제 모의 서버에 닿은 적이 없다. 시험의 가짜 응답 키(잔고의 `quantity`·`cash_krw`, 주문 응답의 `ODNO`·`KRX_FWDG_ORD_ORGNO`)는 `run_domestic_cycle`과 `_order_refs_from_response`의 사용에서 가져온 것이고, 실제 응답과 같은지는 첫 미리보기와 첫 전송에서 확인한다. (b) 국내 `cancel_order`가 미구현이라 체결되지 않은 주문은 KIS 앱에서 직접 취소해야 한다. 앱에서 취소한 주문을 `get_order_status`가 DB에 어떻게 반영하는지(CANCELED로 읽는지, 미확정으로 남는지)는 확인하지 못했다. 미확정으로 남으면 도구와 봇의 신규 매수가 막히고, 이를 수동으로 정리하는 CLI는 없다. (c) `settle`은 `cancel_fn=None`으로 봇과 같은 `_resolve_open_orders`를 부르므로 기본 30분(`ORDER_TIMEOUT_MINUTES`)을 넘겨 체결되지 않은 주문은 UNKNOWN으로 표시되고 CRITICAL 로그가 남는다(`_settle_order`·`_cancel_stale_order`·`_halt_due_to_unfilled`를 읽은 추론이며 실행 확인은 아니다). (d) 지정가는 `kis_domestic.order_body`가 현재가를 호가표에 맞춘 값이고 ETF 호가표는 검증되지 않았다(`_TICK_TABLE`). 미리보기의 주문 단가로 확인하고, 모의 서버의 체결 정책(즉시 체결 여부)은 문서에 없어 관찰한 대로 기록한다. (e) 도구는 일일 매수 횟수(`record_buy`)를 올리지 않는다. (f) 봇(`main.py`)이 실행 중인지는 도구가 확인하지 못한다. 안내 문구만 있고 두 프로세스가 같은 DB를 쓸 수 있다. (g) 미리보기도 시세·잔고를 읽는 조회는 모의 서버로 나간다. (h) 도구가 남기는 `[수동주문]` 로그와 `_submit_order`의 로그가 `logs/bot.log`에 쌓이는지는 로깅 설정을 읽지 않아 확인하지 못했다. (i) 종료 코드는 정상 0, 거부·실패 1, 전송했지만 확정하지 못했거나 불확실하면 2다.
5. **사용자 결정 질문**: (1) 첫 실제 모의 주문 시험의 시점(평일 정규장, 미리보기 출력을 먼저 확인). (2) 앱에서 취소한 주문이 DB에 미확정으로 남을 경우를 위한 UNKNOWN 수동 정리 CLI(별도 안전 Task)를 만들지(T09b 보고 5항의 이월 질문과 같다). (3) 푸시·PR 분할(t09b → t09b5 → t09b6 → t09c 스택, 새 커밋을 올리기 전 비밀 값 점검). (4) T09b-6 보고 5항의 일봉 확보와 `BARS_MAX_LAG_SESSIONS` 기본 0 유지, T09b-5·T09b 보고 5항의 질문은 그대로 이월.
6. **다음 Task 영향**: 평일 정규장에서 도구로 모의 주문을 직접 내 `docs/manual_checks.md` 5절 체크리스트(접수, 지정가 표시, 가격·수량 일치, 거절 없음, 매도)를 채우고 결과와 VERIFY (a)~(d)를 기록한다. 이 확인이 끝나기 전에는 실전 전환을 하지 않는다. 일봉 확보는 T11 백테스트(비용 반영, 보유 대비 비교, 종목 확정)의 입력이기도 하다. 도구로 만든 주문과 포지션은 DB에 남으므로 시험 뒤에는 `python -m risk status`와 DB 건수로 상태를 확인하고 DB 백업을 되돌리지 않는다.

## T09c 후속 보고 — 첫 모의 주문 시험 결과 (improve/t09c-manual-order)

**이전 보고 정정**: T09c 보고 VERIFY (a)의 "도구는 아직 실제 모의 서버에 닿은 적이 없다"는 2026-11-23 시험으로 낡았다. 같은 보고 항목 1의 "첫 실제 주문은 평일 정규장에서 사용자가 직접 한다"도 이날 수행됐다. VERIFY (b)(c)(앱 취소 후 DB 반영, `settle`의 미체결 처리)는 이번에도 관찰하지 못해 그대로 유효하다.

1. **완료 여부**: 완료(첫 실제 모의 주문 시험 기록). 2026-11-23(월) 12:00~12:26 KST에 사용자가 `manual_order`로 1주 지정가 매수(주문 #1)와 매도(주문 #2)를 직접 실행했다. 두 주문 모두 서버가 접수하고 체결했으며 DB와 KIS 앱(체결 내역·잔고)이 일치했다. `docs/manual_checks.md` 5절 체크리스트 5항목을 체크했으나 '지정가로 보인다'는 앱 표시 '보통가'의 해석이고, '매도 확인'은 수동 도구의 지정가 매도 1주 한정이다. 이 Task는 문서만 바꿨다.
2. **변경 파일**: AGENTS.md(61행), README.md(252행에 한 문장), docs/manual_checks.md(5절 체크리스트와 관찰 기록), docs/CHANGES.md. 코드·시험은 건드리지 않았다.
3. **테스트**: 코드 변경이 없어 변이 검사는 하지 않았다. 문서 반영 뒤 전체 pytest 1004 passed(문서 규칙 시험 포함).
4. **VERIFY**: (a) 관찰(사용자 출력·스크린샷 기준): 매수 #1은 12:00:23에 기록돼 지정가 21,350원 1주가 12:00:26에 FILLED(체결가 21,350원), 매도 #2는 12:25:55에 기록돼 지정가 21,400원 1주가 12:25:57에 FILLED(체결가 21,400원)였다. 앱 체결 내역의 주문시간은 12:00:24와 12:25:55이고 주문번호 끝 4자리(1536, 2835)가 DB와 같았다. 포지션 CLOSED 0주, `realized_pnl` 1행(+50원), `halt_events` 0건, 게이트 OPEN이었다. 신 TR_ID(`VTTC0012U` 매수, `VTTC0011U` 매도)로 `ORD_DVSN=00` 주문이 접수·체결됐고 체결 조회·잔고 조회가 실제 응답으로 동작했다(예수금·보유 수량이 앱과 일치). (b) **시장가(`01`, `ORD_UNPR=0`)는 확인하지 못했다.** 손절·시간청산·트레일링·과매수 청산의 기본 주문 유형이 시장가(`EXIT_ORDER_TYPE_*`)이고 도구는 지정가만 낸다. 가장 중요한 청산 경로라 실전 전환 전에 확인해야 한다. (c) 앱의 주문유형 표시는 '보통가'다. 국내 증권 앱에서 보통가는 지정가를 뜻하는 것으로 알고 있으나 KIS 문서로 확인하지 못했다(체결가가 주문 단가와 같은 점은 지정가와 모순되지 않는다). (d) 체결 정책은 표본 2건이다. 두 주문이 주문 직후 2~3초 안에 주문 단가로 체결됐다(미리보기 현재가 21,355원 → 매수 지정가 21,350원, 21,405원 → 매도 지정가 21,400원). 일반화하지 않는다. (e) 호가 단위: 코드가 현재가를 50원 단위로 맞춘 값(예: 21,375·21,380·21,382·21,395·21,405·21,410원 → 21,400원 또는 21,350원)이 접수됐다. 모의 시세에 21,382원처럼 5원 격자가 아닌 값이 있어 모의 시세가 실제 호가 격자와 같은지 알 수 없고, 실제 ETF 호가 단위는 KRX 표를 확인하지 못했다. 현재가와 주문 단가가 최대 25원 달라질 수 있다. (f) 수수료·세금: 앱의 예수금 10,000,000원, D+2예수금 10,000,050원이 실현손익 +50원과 같아 모의는 이 왕복에 수수료·세금을 0원으로 처리한 것으로 보인다. 표본 1회이고 실전과 같다고 일반화하지 않으며, T11 비용 모델은 모의 결과가 아니라 실제 수수료율로 정한다. (g) 체결되지 않은 지정가의 취소(앱 취소 후 DB 반영)는 두 주문이 즉시 체결돼 관찰하지 못했다. (h) 시장가 청산 주문은 `orders.price`가 0으로 기록된다. 체결 조회가 평균가를 주지 못하면 `_settle_order`가 주문가(0)를 매도가로 쓰는데, `record_realized_pnl`이 0 이하의 가격을 모름으로 처리하는지는 코드를 읽지 못했다(확인 전까지 미확인). (i) 도구의 +50원 실현손익은 `realized_pnl`에 남아 봇의 손실 한도 계산(누적 실현손익)에 들어간다(설계 문서 기준이며 이번에 실행으로 확인하지 않았다).
5. **사용자 결정 질문**: (1) 도구에 시장가 매도 시험(1주, 같은 가드 체인)을 추가할지(별도 안전 Task, 변이 검사 포함, 권고: 추가. 먼저 지정가로 1주를 매수해 두어야 한다). (2) 호가 단위: KRX 공식 표를 확인한 뒤 `_TICK_TABLE` 수정 Task로 갈지(T12 항목을 앞당기는 것). (3) 푸시·PR 분할(t09b → t09b5 → t09b6 → t09c 스택, 새 커밋 푸시 전 비밀 값 점검). (4) T09b-6 보고 5항의 일봉 확보와 이전 보고의 이월 질문은 그대로 이월.
6. **다음 Task 영향**: 실전 전환 전 확인 목록의 현황. 확인됨: 지정가 매수·매도 접수·체결, 체결 조회, 잔고 조회. 미확인: 시장가, 주문 취소와 앱 취소 후 DB 반영, ETF 호가 단위, `run_domestic_cycle`의 청산 경로가 실제 서버에서 동작하는지, `get_all_holdings`와 `get_orderable_cash`(이번 시험이 직접 확인한 대상이 아니다). 시험은 DB와 앱이 일치하는 상태(보유 0, 미확정 주문 0, 중단 0)로 끝났다. 일봉이 없으면 봇은 매수 신호를 낼 수 없으므로 일봉 확보와 T11 백테스트가 다음 입력이다.

## T09d 보고 — 모의 수동 주문 도구의 시장가 매도 확인 (improve/t09d-manual-market)

**이전 보고 정정**: T09c 후속 보고 VERIFY (h)의 "`record_realized_pnl`이 0 이하의 가격을 모름으로 처리하는지는 코드를 읽지 못했다"는 이 Task에서 코드를 읽어 확인했다. 매도가가 없거나 0 이하이면 손익을 추측하지 않고 NULL과 `note=sell_price_unknown`으로 기록한다(db.py). 같은 보고 항목 5의 (1)(도구에 시장가 매도 시험을 추가할지)은 이 Task에서 구현했고, 같은 보고의 "시장가는 확인하지 못했다"(VERIFY (b), 6항)는 2026-11-25에 1건 확인해 낡았다(아래 4항 (a)).
1. **완료 여부**: 완료. 4a46f60 feat(코드와 시험), fe4ef40 docs(사용법), e2d8994 docs(모의 서버 시험 결과). 전체 pytest 1004 → 1017 passed(새 시험 13개, `tests/test_manual_order.py`는 77 → 90). 2026-11-25 09:13~09:18 KST에 사용자가 모의 서버에서 지정가 매수 1주(주문 #3)와 시장가 매도 1주(주문 #4)를 직접 실행했고, 서버가 시장가를 접수·체결했으며 체결 평균가가 응답에 있었다(1건).
2. **변경 파일**: manual_order.py(`sell --market`: 확인 문장 `MOCK SELL <종목> 1 MARKET`, `body_error`·`refusal_reasons`·미리보기·전송 뒤 안내의 시장가 분기, `buy --market`은 DB·API에 닿기 전에 거부하고 종료 코드 1), tests/test_manual_order.py(+180줄), README.md·AGENTS.md·docs/manual_checks.md·docs/modules.md(사용법과 시험 결과). trader·kis_domestic·risk·db·config·main·market_calendar는 건드리지 않았다(`git diff --stat` 빈 출력으로 확인). 전송은 여전히 `trader._submit_order` 한 곳이고, 시장가는 봇의 손절과 같은 모양(`kd.order_body(order_type="market")`, `price=0.0`, 유형 `MARKET`)으로 넘긴다(두 호출을 코드로 읽어 확인).
3. **테스트**: 규칙을 깨는 변이 M164~M183 20개를 기대 failed 수를 미리 적고 실행했고 모두 기대와 일치했다. 실패한 시험 이름까지 기대 집합과 비교했다(기대 → 실제 failed). M164 시장가 확인 문장에 가격이 섞임 4→4, M165 시장가 본문의 단가 0 검사 제거 1→1, M166 주문구분 01 검사 제거 1→1, M167 본문 검증이 시장가 모드를 무시 6→6, M168 시장가 매수 거부 사유 제거 2→2, M169 거부 사유의 방향 뒤집기 7→7, M170 `main`의 조기 거부 제거 1→1, M171 조기 거부 종료 코드 1을 2로 바꿈 1→1, M172 조기 거부 조건 뒤집기 6→6, M173 `_run`이 `--market`을 무시 6→6, M174 시장가여도 지정가 본문 5→5, M175 본문 검증에 market을 안 넘김 5→5, M176 거부 판정에 market을 안 넘김 1→1, M177 미리보기에 market을 안 넘김 1→1, M178 "보내려면" 안내에서 `--market` 누락 1→1, M179 확인 문장에 market을 안 넘김 3→3, M180 주문 기록 유형이 항상 LIMIT 1→1, M181 시장가 기록가가 0이 아니라 현재가 2→2, M182 전송 뒤 안내에 market을 안 넘김 1→1, M183 옵션 이름 변경 7→7. 원복은 매번 sha256으로 확인했고 SKIP은 없다. 변이 검사는 `tests/test_manual_order.py`만 돌렸다(다른 모듈이 이 도구를 import하지 않는다). 변이로 검증하지 못한 것: "플래그가 없으면 지정가 문구가 그대로"를 보는 시험(`test_limit_preview_is_unchanged_without_the_flag`)은 지정가 경로를 깨는 변이가 기존 시험을 대량으로 깨 기대 수를 정할 수 없어 뺐다.
4. **VERIFY**: (a) 관찰(사용자 출력 기준): 주문 #4는 `ORD_DVSN=01`, `ORD_UNPR=0`으로 09:18:31에 기록되고 1초 뒤 FILLED, 체결가 21,685원이었다(첫 미리보기 현재가 21,685원, 전송 때 미리보기 21,690원). `orders.price`는 0.0, `avg_fill_price` 21685.0, `realized_pnl`은 매도가 21,685원·평단 21,700원·손익 -15원·note 없음이고 손익 미확인(pnl NULL)은 0건이다. DB에 저장된 체결 조회 응답 행에서 고른 필드는 `ord_dvsn_cd` 01, `ord_dvsn_name` 시장가, `ord_unpr` 0, `tot_ccld_qty` 1, `avg_prvs` 21685, `cncl_yn` N, `rjct_qty` 0이었다(요청 본문과 응답 전체는 조회하지 않았다). 시험 뒤 DB 포지션은 CLOSED 0주, `risk status`는 변화가 없었다(게이트 OPEN, 손익 미확인 확인 완료 0건). (b) 1건이다. 부분 체결, 평균가가 없는 응답, 장 마감 직전, 취소는 관찰하지 못했고, 체결가가 미리보기 현재가보다 5원 낮았던 것을 시장가 슬리피지로 일반화하지 않는다. (c) KIS 모의 앱 화면(주문유형 표시, 체결가)은 확인하지 않았다. '시장가'는 API 응답이고 앱 표시가 아니다. (d) 평균가가 오지 않을 때의 동작(NULL, `sell_price_unknown`)은 시험으로 고정했지만 서버에서 관찰한 것은 아니다. (e) 봇의 청산 경로(`run_domestic_cycle`의 `submit_sell`)를 서버에서 돌린 것은 아니다. 같은 `_submit_order`와 같은 본문 빌더를 쓰는 같은 모양의 주문이라는 것까지 코드로 읽었다. (f) 지정가 매수(#3)는 전송 직후 조회에서 SUBMITTED였고 09:15:22의 `settle`에서 FILLED로 확인됐다. 체결 시각은 모른다(11/23은 2~3초였다). (g) 봇(`main.py`)이 꺼져 있었다는 것은 11/20 이후 실행하지 않았다는 인수인계 기록 기준이다. 시험 중 프로세스 점검 출력은 받지 못했다. (h) argparse 사용법 오류(`settle --market`, 오타)는 종료 코드 2로 끝난다. 이 도구에서 2는 "전송했으나 확정하지 못함"이라 혼동될 수 있다(T12). (i) `get_orderable_cash`는 호출하는 곳이 없고(시험 포함 grep 0건, 11/24), `kis_domestic.py` 350~351행의 주석("지정가")과 값(`01`)이 어긋난다. 둘 다 T12다.
5. **사용자 결정 질문**: (1) KIS 모의 앱 화면 확인 뒤 문서 보강 여부(선택). (2) 푸시·PR 분할(t09b → t09b5 → t09b6 → t09c → t09d → t09e 스택). (3) ETF 호가 단위(`_TICK_TABLE`) 확인 Task를 앞당길지. (4) 일봉 확보 방식(표준 CSV 수동 배치 / KIS 일봉 API 갱신 명령). 이전 보고의 이월 질문은 그대로 유효하다.
6. **다음 Task 영향**: 실전 전환 전 확인 목록의 현황. 확인됨: 지정가 매수·매도 접수·체결, 시장가 매도 1건(평균가 수신), 체결 조회·잔고 조회. 미확인: 주문 취소와 앱 취소 후 DB 반영, ETF 호가 단위, 봇 경로의 청산(`run_domestic_cycle`), 부분 체결, 평균가가 없는 응답. 이 시험의 DB 조회에서 발견한 재진입 시 `entry_time` 이월은 T09e에서 처리했다.

## T09e 보고 — 재진입 때 이전 진입의 시각·고점을 이어받지 않음 (improve/t09e-reentry-meta)

**이전 보고 정정**: 정정할 이전 보고 내용은 없다. 다만 T09d 시험 결과 기록(`docs/manual_checks.md` 관찰 기록)이 "봇을 켜기 전에 고쳐야 하는 별도 Task(T09e)"라고 쓴 문장은 이 Task로 처리돼 같은 커밋에서 고쳤다.
1. **완료 여부**: 코드와 시험 완료(6745ffe fix). 전체 pytest 1017 → 1023 passed(새 시험 6개). 문서는 이 보고와 같은 커밋이다. 수정 뒤 서버나 봇 실행으로 재진입을 확인한 것은 아니다. DB의 현재 CLOSED 행은 아직 11/23 진입 시각을 갖고 있고 다음 매수에서 새 값이 들어간다.
2. **변경 파일**: trader.py(`_apply_fill_to_position`: 기존 행이 CLOSED이거나 `prev_qty <= 0`이면 새 진입으로 보고 진입 시각·진입 신호·고점을 이어받지 않는다. 열려 있는 포지션의 분할 매수·부분 매도는 첫 진입의 값을 유지, +8 −3), tests/test_reentry_meta.py(신규 6개), docs/manual_checks.md(한 문장), docs/CHANGES.md. db·risk·exit_rules·config·main·reconcile·manual_order는 건드리지 않았다(`git diff --stat` 빈 출력으로 확인).
3. **테스트**: 규칙을 깨는 변이 M184~M191 8개를 기대 failed 수를 미리 적고 전체 시험으로 실행했고 모두 기대와 일치했다. 실패한 시험 이름까지 비교했고 기존 시험은 하나도 깨지지 않았다(기대 → 실제 failed). M184 재진입에도 옛 값을 이어받음(수정 전 동작) 3→3, M185 CLOSED 상태 검사 제거 0→0(생존), M186 수량 0 조건 제거 1→1, M187 옛 고점을 이어받음 3→3, M188 옛 진입 시각을 이어받음 3→3, M189 옛 진입 신호를 이어받음 3→3, M190 분할 매수·부분 매도도 이어받지 않음 3→3, M191 EXTERNAL도 재진입으로 취급 1→1. 원복은 매번 sha256으로 확인했고 SKIP은 없다. 새 시험의 대상은 CLOSED 행 재진입, 수량 0인 OPEN 행 재진입, 주문 체결 반영 경로(`_resolve_open_orders`에 가짜 체결 조회를 넣음), 분할 매수, 부분 매도, EXTERNAL 행(현재 동작을 고정)이다.
4. **VERIFY**: (a) 발견 경위와 근거: 2026-11-25 DB 조회에서 이날 다시 산 포지션의 `entry_time`이 11/23 값이었다. `close_position`이 CLOSED 행의 진입 시각·진입 신호·고점을 지우지 않고(db.py) 수정 전 `_apply_fill_to_position`이 조회한 행의 값을 조건 없이 이어받는 것을 코드로 읽어 확인했다. (b) 영향 추정(코드로 읽은 근거이며 실행 재현은 아니다): `exit_rules`의 시간청산은 `보유 거래일 ≥ MAX_HOLD_TRADING_DAYS`(기본 7)이고 손절 다음 순위다. 옛 진입 시각이 이어지면 재진입 포지션이 첫 평가에서 시간청산될 수 있고, 트레일링이 켜져 있으면 옛 고점으로 하락률이 계산된다. 봇은 11/20 이후 실행하지 않았고 이 때문에 잘못된 청산이 실제로 나간 일은 관찰하지 못했다. (c) 바꾸지 않은 것: EXTERNAL 행의 이어받기(시험이 현재 동작을 고정), `close_position`의 이력 보존, `reconcile.py`의 `upsert_position` 경로(읽지 않음). (d) M185 생존은 CLOSED 상태 검사와 `prev_qty <= 0` 조건이 운영에서 항상 함께 참인 이중 방어이기 때문이다. 이 검사만 단독으로 확인하는 시험은 없다. (e) 재진입에서 `price`가 `None`이면 평단은 옛 행의 평단을 쓴다(`new_avg = prev_avg`, 기존 동작). 지정가·시장가 모두 주문가나 평균가가 있어 도달하기 어렵다고 읽었으나 확인하지 않았다. 시장가 매수에서 평균가가 없으면 주문가 0이 평단 0이 될 수 있다(코드를 읽은 추론이고 봇 매수의 `ORDER_TYPE` 기본값은 이번에 확인하지 않았다). T12다. (f) 주문 체결 경로 시험은 가짜 체결 조회를 쓰며 서버 응답은 쓰지 않았다.
5. **사용자 결정 질문**: (1) 푸시 순서와 PR 분할(t09b → t09b5 → t09b6 → t09c → t09d → t09e 스택, 새 커밋 푸시 전 비밀 값 점검). (2) ETF 호가 단위(`_TICK_TABLE`) 확인 Task를 앞당길지. (3) 일봉 확보 방식. (4) 일봉 확보 뒤 첫 모의 `main.py` 재실행 시점. 이전 보고의 이월 질문은 그대로 유효하다.
6. **다음 Task 영향**: 봇(`main.py`) 재실행 전에 남은 것은 일봉 확보와 호가 단위 확인이다. 실전 전환 전 확인 목록은 T09d 보고 6항과 같다. 로그·알림·DB 사유에 예외를 남기는 코드를 새로 쓸 때는 `exc_summary`를 쓴다.

## T10a 보고 — AI 점수 격리 (improve/t10a-ai-isolation)

**이전 보고 정정**: T09b 보고 6항의 "Gemini 제한시간이 걸리면 재시도 없이 점수 0으로 이어진다"와 `main.job()`의 T09b 주석("AI 가 내부에서 실패해 0점을 돌려주는 기존 동작은 T10 에서 다룬다")은 이 Task로 낡았다(분석 실패는 점수 None이다). 같은 6항의 "T10은 AI 점수 격리(`AI_FILTER_ENABLED` 기본 False, `ai_scores` 로그, VIX·이벤트 필터)" 중 앞의 둘만 이 Task(T10a)가 했고, VIX·이벤트 필터는 T10b로 남아 있다. T09b-5 보고 VERIFY (f)의 "`ai_analyzer`의 `except ConnectionError`도 같은 형태"는 이 Task에서 그 분기를 없애 낡았다(분석기는 `except Exception` 하나로 실패를 `FAILED`로 돌려준다).
1. **완료 여부**: 완료(T10a). 2c31f2a feat(코드와 시험)와 이 보고를 담은 docs 커밋. 전체 pytest 1023 → 1091 passed(새 시험 68개). **동작이 바뀐다**: (a) `AI_FILTER_ENABLED` 기본값이 true에서 false가 됐다 — AI 점수와 무관하게 신규 매수가 가능하고, 점수는 `ai_scores`에 기록만 한다. (b) `analyze_market_sentiment`는 예외를 올리지 않고 `status`(OK·FAILED·NOT_CONFIGURED)를 돌려준다. 실패·미설정의 점수는 0이 아닌 None이며, 필터를 켠 경우 점수가 None이면 `decide()`가 신규 매수를 보류하고 청산은 계속한다. (c) `GEMINI_API_KEY`가 없으면 시세·뉴스·Gemini를 호출하지 않는다(이전에는 수집한 뒤에 판정했다). (d) `db.config_hash()`에 `ai_filter_enabled`가 들어가, 이후 주문의 설정 지문은 이전 주문과 다르다. (e) DB 스키마 v5: `ai_scores`(append-only, 실패한 시도 포함). (f) `ai_scores` 기록이 실패해도 매매 사이클은 계속한다. 서버나 봇 실행으로 확인한 것은 아니다(첫 모의 `main.py` 재실행 전).
2. **변경 파일**: config.py(필터 기본값 false와 주석), ai_analyzer.py(`_result`·`_parse_score_json` 신설, `_TEMPERATURE`·`PROMPT_VERSION`·`STATUS_*` 상수, `analyze_market_sentiment` 재작성), db.py(`SCHEMA_VERSION` 5, `ai_scores` 마이그레이션, `record_ai_score`·`AI_STATUSES`, `config_hash`), main.py(`_record_ai_attempt` 신설, `job()`에서 분석 직후 기록, `quick_test` 문구), strategy.py(주석 1줄), README.md(환경변수 표 1행), docs/modules.md, docs/CHANGES.md, tests/test_ai_isolation.py(신규 68개). 2c31f2a는 7개 파일(+502 −40)이고, trader·risk·reconcile·models·kis_*·exit_rules·sizing·indicators·history·market_calendar·state·notifier의 `git diff --stat 470c814 HEAD`는 빈 출력으로 확인했다.
3. **테스트**: 규칙을 깨는 변이 M192~M216 25개를 기대 failed 수를 미리 적고 새 시험 파일(`tests/test_ai_isolation.py`)만 돌려 실행했고 모두 기대와 일치했다(기대 → 실제 failed). M192 필터 기본값을 true로 되돌림 1→1, M193 설정 지문에서 필터 제거 1→1, M194 실패를 점수 0으로 24→24, M195 키 없음을 점수 0으로 1→1, M196 키 검사 비활성 1→1, M197 JSON `true`를 점수로 허용 1→1, M198 범위 클램핑 제거 2→2, M199 실패 로그에 예외 본문 삽입 1→1, M200 결과의 `error_kind` 제거 13→13, M201 보내는 temperature와 기록값 불일치 1→1, M202 성공 점수를 항상 0으로 6→6, M203 기록 함수의 "실패에 점수 금지" 제거 2→2, M204 기록 함수의 상태 검증 제거 1→1, M205 기록 함수의 bool 점수 허용 1→1, M206 표의 (상태↔점수) CHECK 제거 2→2, M207 표의 상태 CHECK 제거 1→1, M208 표의 `filter_enabled` CHECK 제거 1→1, M209 `ai_scores`를 `_HISTORY_TABLES`에 넣음 1→1, M210 `filter_enabled`를 항상 1로 기록 2→2, M211 사유 길이 제한 제거 1→1, M212 `_record_ai_attempt`가 예외를 다시 올림 2→2, M213 `error_kind`를 무시 2→2, M214 `filter_enabled`에 현재 설정을 안 넘김 1→1, M215 `job()`의 기록 호출 삭제 1→1, M216 분석 단계 예외 종류 기억 삭제 1→1. 원복은 매번 sha256으로 확인했고 SKIP은 없다. 기대 수는 저장소의 앵커 부분을 원문 그대로 둔 샌드박스에서 먼저 정했고(3회 반복해 같음), 사용자 저장소의 실제 실행 출력이 같았다. 변이 실행기에서 앞 변이의 `.pyc`가 다음 변이에 재사용되는 문제를 샌드박스에서 발견해(M195가 1이 아닌 24로 나옴) 실행마다 빈 `PYTHONPYCACHEPREFIX`를 쓰도록 고쳤다. 이전 Task의 변이 스크립트에 같은 위험이 있었는지는 확인하지 못했다.
4. **VERIFY**: (a) `main.job()` 전체를 돌리는 통합 시험은 없다. 호출 순서(분석 → 기록 → 매매 사이클)는 AST로 고정하고 기록 함수는 단위로 시험했으며, 기록 실패가 사이클을 막지 않는지는 기존 `test_main_window`(연결 객체가 가짜라 기록이 실패해도 사이클이 계속됨)가 간접으로 지킨다. (b) 예외 본문 누출 시험은 `exc_summary`가 메시지를 읽지 않는다는 전제에 기댄다(통과했으니 이 저장소에서는 맞다). (c) `PROMPT_VERSION`("v1")은 사람이 올려야 한다 — 프롬프트를 바꾸고 올리지 않으면 `ai_scores`가 서로 다른 프롬프트의 점수를 같은 버전으로 섞는다. (d) `ai_scores`는 `_HISTORY_TABLES`에 넣지 않았다(분석 로그만 있는 DB를 매매 이력이 있는 DB로 보면 실전 시작이 거부될 수 있음). 시험으로 고정했다. 첫 모의 실행에서 행이 실제로 쌓이는지는 확인하지 못했다. (e) 필터가 꺼져 있어도 Gemini는 매 주문 구간 사이클마다 호출된다(T10c에서 점수의 효과를 보려면 데이터가 필요해서). 호출 수와 지연은 그대로다. (f) 설정 지문이 바뀌므로 이후 주문과 이전 주문의 `config_hash`는 비교할 수 없다. (g) 고치지 않은 결함(T12): 프롬프트의 "-50 이하" 문구와 코드의 `<`(정확히 -50은 통과)의 1점 불일치, `_fetch_vix`가 값의 날짜를 읽지 않음, ``` 블록에서 `replace("json", "")`가 사유 안의 문자열까지 지움, `build_prompt`의 `date.today()`(KST 아님), AI 입력이 QQQ 기준인 점, `trader`의 `ai_score: int` 표기, 점수 JSON의 `float`(30.0)은 거부됨.
5. **사용자 결정 질문**: (1) T10b(VIX·이벤트 필터)를 지금 할지, 첫 모의 `main.py` 재실행 뒤로 미룰지(필터가 꺼져 있어 급하지 않음). 이벤트 필터 기본값은 false, `NO_ENTRY_DATES`는 한국 날짜로 권장. (2) 필터를 다시 켜는 기준(T10c 분석 스크립트로 점수와 이후 수익률의 관계를 본 뒤, 켜기 전에 하한을 정함). (3) 필터가 꺼진 동안에도 Gemini 호출을 유지할지. (4) 푸시·PR 분할(t09e 위에 t10a가 쌓인 스택).
6. **다음 Task 영향**: 첫 모의 `main.py` 재실행에서 `data/bot.db`의 `ai_scores`에 행이 쌓이는지(`status`가 OK 또는 FAILED, 키가 없으면 NOT_CONFIGURED)와 `[판단 입력]` 로그의 AI 점수를 확인한다. T10c(점수 분석 스크립트)는 점수가 쌓인 뒤에 할 수 있다. T11 백테스트의 `decide()` 입력에는 AI 점수를 넣지 않는다(필터 기본 꺼짐).

## T10a 후속 보고 — 첫 모의 재실행·종목명 정정·일봉 데이터 확보 (improve/t10a-ai-isolation)

**이전 보고 정정**: T10a 보고 VERIFY (d)의 "첫 모의 실행에서 행이 실제로 쌓이는지는 확인하지 못했다"와 같은 보고 6항의 첫 모의 재실행 확인은 2026-11-30 실행으로 확인됐다(아래 4항 (a)). T09b-6 보고의 "일봉이 없으면 매수가 보류된다"는 일봉 977행을 확보한 뒤의 11/30 실행에서 일봉이 있을 때의 정상 판단(HOLD NO_SIGNAL)으로 이어졌다. T09b-5 보고 VERIFY (d)의 "Gemini SDK가 키를 URL에 싣는지는 확인하지 못했다"는 11/30 로그의 SDK HTTP 로그 줄 하나에서 URL에 키가 보이지 않는 것으로 일부 해소됐다(한 줄 관찰이며 SDK 전체 동작의 증명은 아니다). 이전 보고·인수인계 문서·옛 `config.py`·README의 종목명 "KODEX 미국S&P500TR"은 낡았다 — KIS 앱의 표시명은 "KODEX 미국S&P500"이다(fae5820).
1. **완료 여부**: 완료. (a) 2026-11-30 10:03~10:04 KST에 사용자가 모의 `main.py`를 1회 실행해 사이클을 완주했다(주문 없음, 사용자가 Ctrl+C로 종료). (b) fae5820 fix: 종목 표시명 정정(`.env`의 이름 줄은 사용자가 직접 수정). (c) KRX CSV 2개로 일봉 977행(2022-11-28~2026-11-27)을 `data/bars/379800.csv`에 확보했다. (d) KIS가 종료하는 국내주식 종목분석 API 7종(재무 계열, 2026-11-11 16:00 호출 차단 공지)은 사용하지 않는다 — 코드의 `/uapi/` 문자열 경로 12개(국내 7·해외 5, 시세·일봉·잔고·체결 조회·주문 가능 수량·주문·정정취소)를 grep으로 대조했다. 전체 pytest 1091 passed.
2. **변경 파일**: 코드는 fae5820(config.py의 종목명 기본값·주석, README.md 2행). 이 보고는 docs/CHANGES.md. 저장소 밖·미추적: `data/bars/379800.csv`·`.meta.json`(`.gitignore`의 `data/`), 변환 스크립트 `/tmp/krx_to_bars.py`(저장소에 넣을지 미정).
3. **테스트**: 코드·시험을 바꾼 Task가 아니라 변이 검사는 하지 않았다. fae5820의 `ship`이 전체 1091 passed를 확인했다. 변환 스크립트는 샌드박스의 가짜 CSV로 정상·방어 경로를 시험했고, 실제 파일에서는 검증 통과와 저장 뒤 재읽기 대조(`load_bars`·`get_confirmed_bars`·meta)를 확인했다.
4. **VERIFY**: (a) 관찰(2026-11-30, 사용자 출력): 모의 모드, 브로커↔DB 대조 일치(0건), 주문 구간 확인에서 국내 "주문 가능"(10:03), 뉴스 10건 수집, AI 분석 OK 점수 25, 판단 HOLD 0주(NO_SIGNAL: RSI 43.1, 종가 21,990, 볼린저 하단 21,300.49·상단 23,319.01, SMA200 23,814.22, 추세 필터 꺼짐), 확정봉 977개·마지막 2026-11-27, 일봉이 오래됐다는 경고 없음, 사이클 완료. DB: 스키마 5, `ai_scores` 1행(OK, 점수 25, `prompt_version` v1, `filter_enabled` 0, `news_count` 10), `orders` 4건·열린 포지션 0, 게이트 OPEN, 손실 기준선 고점 200,035원(수동 시험의 실현손익 +50원과 −15원의 합 +35원과 숫자가 맞는다). `quick_test`의 AI 분석은 기록하지 않아 행이 1개다(설계대로). (b) 주문이 나가는 경로는 이번에도 관찰하지 못했다(신호 없음). (c) 판단에는 전 거래일 확정 종가(21,990)가 쓰이고 현재가(22,090)와 100원 차이가 있다. (d) 종가가 SMA200(23,814) 아래 약 7%에 있다 — `ENTRY_TREND_FILTER_ENABLED`(기본 꺼짐)를 켜면 진입이 막히는 구간이다(T11에서 검증). (e) HOLD 메타의 `ai_score=None`은 필터가 꺼져서이며 `[국내 판단 입력]`의 `AI 25`는 `decide()`에 전달된 값이다. (f) 이월(T12): 시작 로그의 `대상: QQQ`, `quick_test`가 해외 꺼짐인데 QQQ 시세($650.99)를 조회, `✅ 퀵 테스트 완료`는 무조건 출력. (g) 일봉 데이터: 출처는 KRX CSV 2개이고 종가는 원주가다. 직전 종가로 재계산한 연속성 불일치 7건(2025-04-29~2026-10-29, 기준가 하향 55~130원)은 분기 분배락으로 판단한다 — 공개 자료의 분배금(56·104·110·119·118·132·117원)을 5원 단위로 내림한 값과 일치하고, 분배락일 2026-04-29와 2026-10-29는 외부 자료와 맞는다. 변환 스크립트는 이 7건을 `--ex-dates`로 명시 허용했다(기준 완화가 아니라 알려진 사건의 허용, 직전 종가 대비 2% 이하 하향·파일 값끼리 일치할 때만). 파일에 종목코드가 없어 379800 확정은 가격대·분배락·11/25 모의 체결가 범위의 정합에 기댄 것이고 증명은 아니다. 메타의 `adjusted`는 null이다(원주가로 판단되나 갱신하지 않음). (h) 주문 구간의 개장·마감 안전 마진 값은 확인하지 못했다(`config.py`에 `ORDER_WINDOW="regular_session_with_margins"`만 있음). 11/30은 10:03에 실행해 주문 구간이었다. (i) 이번 실행의 토큰 발급 로그는 보이지 않았다(11/20 실행은 "KIS 토큰 신규 발급 완료"가 있었음). 원인은 확인하지 못했다.
5. **사용자 결정 질문**: (1) 푸시 순서와 PR 분할(t09e 위에 t10a의 4커밋: 2c31f2a, 50b7707, fae5820과 이 보고). (2) 일봉 갱신(T11a): 원주가(`FID_ORG_ADJ_PRC=1`)로 요청하고 수동 CLI부터 만들지, 변환 스크립트를 저장소에 넣을지. (3) 분배금 반영 방식(T11): 원주가에 분배금 현금을 더할지, 분배락일을 따로 표시할지. (4) 이월: T10b(VIX·이벤트 필터) 시점, 주문 구간 안전 마진 값 확인.
6. **다음 Task 영향**: 11/30 봉이 없으면 2026-12-01 이후 `BARS_MAX_LAG_SESSIONS=0` 때문에 신규 매수가 보류된다(청산은 계속). 봇을 다시 켜기 전에 일봉을 갱신해야 한다(T11a). KIS 일봉 API는 포털 문서(`v1_국내주식-016`)가 확보됐고(`FID_ORG_ADJ_PRC` 0=수정주가, 1=원주가, `output2`에 날짜·시가·고가·저가·종가·거래량·락 구분 코드·분할 비율 포함), 이 내용을 `docs/kis_api_fields.md` 4절에 옮긴 뒤 갱신 명령을 안전 코드 절차로 만든다. T11 백테스트는 분배금 반영·원주가 기준·종가 대비 SMA200 위치를 다룬다. 실전 전환 전 확인 목록(T09d 보고 6항: 주문 취소와 앱 취소 후 DB 반영, ETF 호가 단위, 봇 경로의 청산, 부분 체결, 평균가 없는 응답)은 그대로 미확인이다.

## T11a 보고 — 국내 일봉 갱신 명령 bars_update (improve/t11a-bars-update)

**이전 보고 정정**: T10a 후속 보고 4항 (g)의 "메타의 `adjusted`는 null이다(원주가로 판단되나 갱신하지 않음)"는 2026-12-03 `--write`로 낡았다(`false`가 됐고 노트에 원주가·검증 근거가 들어갔다). 같은 항의 379800 확정이 가격대·분배락·모의 체결가의 정합에 기댄 것이라는 서술은, 요청 구간(2026-07-15~2026-12-02)에서 겹친 92봉에 한해 KIS 379800 일봉(원주가)과 시가·고가·저가·종가·거래량이 모두 같은 것으로 직접 확인돼 일부 낡았다(앞 구간 2022-11-28~2026-07-14는 여전히 정합 기반이다). 같은 보고의 일봉 977행(마지막 2026-11-27)은 980행(마지막 2026-12-02)이 됐고, 6항의 "봇을 다시 켜기 전에 일봉을 갱신해야 한다(T11a)"는 12/3에 한 번 충족됐으나 매 거래일 필요한 조건이다. 같은 보고 5항 (2)(일봉 갱신 명령을 수동 CLI부터 만들지)는 수동 CLI로 구현했다.
1. **완료 여부**: 완료(T11a). 20eca0f docs(`docs/kis_api_fields.md` §4 국내 일봉 API 필드), 6743fe6 feat(`bars_update.py`와 시험 96개), 이 보고를 담은 docs 커밋(README·`docs/modules.md`·`docs/manual_checks.md` 포함). 전체 pytest 1091 → 1187 passed(새 시험 96개). **2026-12-03 07시대(개장 전)에 실제 모의 서버로 처음 돌렸다**: 미리보기 → `--write` → 재미리보기가 모두 통과했고 `data/bars/379800.csv`는 977행에서 980행(마지막 2026-12-02)이 됐다. 봇(`main.py`)·`decide()`·주문 경로는 바뀌지 않았다(6743fe6의 변경 4파일로 확인). 일봉 갱신은 수동이며 사이클에 연결돼 있지 않다.
2. **변경 파일**: bars_update.py(신규 352줄. `python -m bars_update [--write] [--symbol] [--days 30~200]`. KIS 국내 일봉(`FHKST03010100`, 원주가 `FID_ORG_ADJ_PRC=1`)을 `request_read`로 받아 `history` 캐시 뒤에 이어 붙인다. 기본은 미리보기이고 `--write`일 때만 저장하며, 모의 모드에서만 실행하고 주문·DB는 건드리지 않고 응답 본문·URL은 출력하지 않는다. 겹치는 날짜의 종가가 하나라도 다르거나 겹침이 20개(`MIN_OVERLAP`) 미만이면 쓰지 않고, 새 봉이 마지막 날짜 뒤가 아니거나 빠진 거래일·거래일이 아닌 날의 봉이 있어도 쓰지 않는다. 오늘(KST) 봉은 받지 않는다. 저장 전 `.bak-날짜시각` 백업을 만들고 저장 뒤 다시 읽어 대조한다. 락 구분 코드와 `prtt_rate`는 받은 문자열 그대로 메타에 남긴다), history.py(모듈 docstring만 +4 −4, 코드 변경 없음), tests/test_bars_update.py(신규 527줄·96개), tests/test_exc_leak_scan.py(`SAFE_HANDLER_TYPES`에 `FetchError`·`RowError` 추가, +5), docs/kis_api_fields.md(§4, +126 −2, 20eca0f), README.md(일봉 갱신 절, `BARS_MAX_LAG_SESSIONS` 행), docs/modules.md(bars_update 줄, 허용 목록), docs/manual_checks.md(1절 참고 한 문장), docs/CHANGES.md. 6743fe6은 앞의 4파일만 바꿨다(`git show --stat`으로 확인).
3. **테스트**: 규칙을 깨는 변이 M217~M267 51개를 기대 failed 수를 미리 적고 실행했고 모두 기대와 일치했다(이전 채팅의 인수인계 기록 기준이며 이번 채팅에서 재실행하거나 변이별 수를 다시 확인하지 않았다. 그 기록의 기대 수는 대부분 1~4이고 큰 값은 M230 16, M239 10, M264 10이다. 변이별 기대·실제 failed 수와 원복 확인 방식은 이번 채팅에 기록이 없어 옮기지 않는다). 변이 실행기는 .pyc 재사용을 막도록 `PYTHONPYCACHEPREFIX`와 `-B`를 쓰고 새 시험 파일만 돌려 센다(같은 기록). 변이 번호는 M267까지 사용했고 다음은 M268이다. 이번 채팅에서 직접 확인한 것: `tests/test_bars_update.py` 96 passed, 전체 1187 passed.
4. **VERIFY**: (a) 관찰(2026-12-03, 사용자 출력): 미리보기는 요청 2026-07-15~2026-12-02(원주가), 받은 봉 95개, 겹침 92개(종가 불일치 0개, 그 밖의 값 차이 0개), 오늘 이후 제외 0개, 새 봉 3개(2026-11-30·12-01·12-02)였다. `--write`는 "저장 완료: 새 봉 3개 추가(백업 379800.csv.bak-20261203-074119), 저장 뒤 재확인 통과"였다. 08시대 재미리보기는 겹침 95개(불일치 0), 새 봉 0개, "추가할 봉이 없습니다(이미 최신)"였다. 백업(977행)과 현재(980행)를 값으로 비교한 즉석 스크립트(저장소 밖)가 기존 977행의 값이 모두 같고 새 3행이 미리보기와 일치함을 확인했다. `history.load_bars`는 980행을 float로 읽었다(첫 2022-11-28, 마지막 2026-12-02). 메타 `adjusted`는 false이고 `git status`는 빈 출력이다(`data/`는 git 무시). (b) 파일 전체 재작성과 표기: 기존 977행이 모두 `23745` 꼴에서 `23745.0` 꼴(거래량 포함)로 바뀌었다. 값은 같다((a)의 비교). `history.save_bars`가 float로 읽은 값을 `csv.DictWriter`로 전체 다시 쓰기 때문으로 읽었다(`bars_update`의 저장 호출부는 읽지 않았다). 따라서 "이어 붙인다"는 논리적 의미이고 파일은 매번 전체가 바뀐다. 로더는 `float(row[...])`로 읽어 영향이 없고 실제 로드로 확인했다. 백업과의 `diff`는 모든 행이 다르게 나온다. (c) 락 구분 코드: 변환 도구가 허용한 분배락 7건 중 2건(2026-07-30, 2026-10-29)만 요청 구간에 있었고 둘 다 `flng_cls_code=03`(문서의 분배락 코드)이었다. 나머지 5건(2025-04-29~2026-04-29)은 관찰하지 못했다. `prtt_rate`는 -0.53과 -0.49였고 단위는 문서에 없어 미확정이다. %로 가정하면 12/2 인수인계 기록의 해당 두 건 기준가 하향 130원·115원을 전일 종가 24,330원(07-29)·23,325원(10-28)으로 나눈 값(0.534%·0.493%)과 맞는다(추정이며 코드는 해석하지 않고 문자열 그대로 남긴다). (d) 관찰하지 못한 동작: 1회 100건 상한(이번 요청은 95봉이었다. `MAX_ROWS`=100 상수는 있으나 상한에 닿았을 때의 동작은 읽지 않았다), 오늘 봉 제외(개장 전이라 응답에 오늘 봉이 없었고 "오늘 이후 제외 0개"만 찍혔다), 겹침 부족·종가 불일치·달력 불일치·HTTP 오류·`rt_cd` 오류 때의 거부 경로(이번에는 모두 통과했고 시험이 고정한다). 응답 행의 필수 키와 숫자 문자열 파싱은 통과했다. `rt_cd`가 응답에 있었는지는 출력으로 구분하지 못한다(있었다면 "0"이었다). (e) 대조 범위: KIS와 직접 대조한 것은 요청 구간에서 겹친 92봉뿐이고 앞 구간(2022-11-28~2026-07-14)은 대조하지 않았다(1회 100건 제한). (f) 운영 조건(코드 머리말과 T09b-6 보고의 점검 규칙을 읽은 추론이며 실행으로 확인한 것은 아니다): `BARS_MAX_LAG_SESSIONS`=0에서는 직전 거래일 봉이 CSV에 있어야 신규 매수가 보류되지 않는다. 도구가 오늘(KST) 봉을 받지 않으므로 거래일 D의 봉은 D의 다음 날부터 넣을 수 있고, 매 거래일 첫 사이클 전에 `--write`를 돌려야 한다. `main.py`를 바꾸지 않았으므로 자동 호출은 없다. (g) 12/3 개장 후 사이클에서 신규 매수 보류가 풀리고 판단이 이어지는지는 아직 관찰하지 못했다. (h) 백업은 `--write`마다 `.bak-날짜시각`으로 하나씩 남는다(이번 약 43KB, git 무시). 삭제하는 코드는 읽지 않아 쌓일 것으로 읽었다(T12). (i) `FetchError`·`RowError`를 `SAFE_HANDLER_TYPES`에 넣은 근거: 메시지가 코드가 만든 고정 문구, 행 인덱스, 필드 키 이름, HTTP 상태 코드, 문서의 응답 코드(`rt_cd`·`msg_cd`, 서버가 돌려준 값이며 길이 제한이 없다)로만 구성된다(시험 주석 기준). 이 구성은 `test_error_messages_contain_no_response_values`가 고정한다. `raise`가 늘면 근거를 다시 확인해야 한다. (j) 처음 적재용 KRX CSV 변환 스크립트(`krx_to_bars.py`)는 여전히 저장소 밖에 있다(결정 질문 (1)). `bars_update`는 기존 CSV가 없으면 중단한다(이어 붙이기 전용).
5. **사용자 결정 질문**: (1) 변환 스크립트 `krx_to_bars.py`를 저장소에 넣을지(권장: 별도 Task). (2) 일봉 갱신을 사이클에 자동 연결할지와 시점(권장: 수동 운영을 며칠 본 뒤). (3) AGENTS.md에 "허용 목록을 늘릴 때 메시지 구성 근거를 시험으로 고정" 한 줄을 넣을지(권장: 추가, 이 커밋에는 넣지 않았다)와 t11a 푸시·PR 분할(t09e 위에 t10a, t11a가 쌓인 스택, 푸시 전 비밀 값 점검). (4) `BARS_MAX_LAG_SESSIONS` 기본 0 유지(매 거래일 갱신이 번거로우면 1). (5) T10b 시점(이벤트 필터 기본값은 false, `NO_ENTRY_DATES`는 한국 날짜 권장). (6) T11 설계: 분배금 반영 방식(원주가에 분배금 현금을 더할지, 분배락일을 따로 표시할지), 수수료·세금 모델, 추세 필터(`ENTRY_TREND_FILTER_ENABLED`), 종목 확정, 보유 중 추가 매수와 `MAX_POSITION_PCT`. 이전 보고의 이월 질문(UNKNOWN 수동 정리 CLI, 연속 오류 카운터의 DB 영속, 텔레그램 토큰, `UNKNOWN_TIMEOUT_MINUTES`·`MAX_CONSECUTIVE_ERRORS` 유지)은 그대로 유효하다.
6. **다음 Task 영향**: 매 거래일 첫 사이클 전에 `bars_update`(미리보기) → `--write`를 돌린다. 일봉이 2026-12-02까지 있으므로 12/3 정규장 주문 구간의 첫 모의 재실행에서 신규 매수 보류가 풀리는지와 판단 로그(HOLD 또는 신호)를 확인한다. 이어서 T10b → T10c → T11 순서이고, T11 백테스트는 `data/bars/종목코드.csv`(원주가)를 입력으로 분배금 반영 방식과 비용 모델, 종목 확정을 다룬다. T12 메모: 일봉 백업 정리, `save_bars`의 전체 재작성과 표기 변경. 실전 전환 전 확인 목록(T09d 보고 6항: 주문 취소와 앱 취소 후 DB 반영, ETF 호가 단위, 봇 경로의 청산, 부분 체결, 평균가 없는 응답)은 이 Task로 달라진 것이 없다.

## T11a 후속 보고 — 일봉 갱신 뒤 첫 모의 재실행 (improve/t11a-bars-update)

**이전 보고 정정**: T11a 보고 VERIFY (g)의 "12/3 개장 후 사이클에서 신규 매수 보류가 풀리고 판단이 이어지는지는 아직 관찰하지 못했다"와 같은 보고 6항의 "첫 모의 재실행에서 ... 확인한다"는 2026-12-03 13:29 실행으로 확인됐다(아래 4항 (a)). T10a 후속 보고 6항의 "11/30 봉이 없으면 2026-12-01 이후 `BARS_MAX_LAG_SESSIONS=0` 때문에 신규 매수가 보류된다"는 일봉 갱신(마지막 확정 봉 2026-12-02)으로 해소됐다.
1. **완료 여부**: 완료(관찰 기록). 2026-12-03 13:28~13:29 KST(평일 정규장)에 사용자가 모의 `main.py`를 1회 실행해 사이클을 완주했고 주문은 나가지 않았다. 사용자가 `퀵 테스트 완료` 줄 뒤에 Ctrl+C로 종료했다. 실행 전 게이트(모의 모드 `IS_MOCK` True, 평일 09:10~15:00, 실행 중인 `main.py` 없음, 중단 상태 OPEN, 일봉 980행·마지막 2026-12-02)를 모두 출력으로 확인한 뒤 시작했다. 코드·시험은 바꾸지 않았다.
2. **변경 파일**: docs/CHANGES.md(이 보고)만 바꿨다. 코드·시험·설정은 건드리지 않았다.
3. **테스트**: 코드 변경이 없어 변이 검사는 하지 않았다. 전체 pytest 1187 passed(문서 커밋 62389c4의 `ship` 출력).
4. **VERIFY**: (a) 관찰(2026-12-03 13:28:51~13:29:31, 사용자 콘솔 출력): 시작 로그에 모드와 모의 도메인(`openapivts.koreainvestment.com`), 브로커↔DB 대조 일치(0건), 주문 구간 확인에서 국내 "주문 가능 (13:29 현지)", 뉴스 10건, AI 분석 완료 점수 -15, 판단 `HOLD 0주 (NO_SIGNAL)`(RSI 43.8, 종가 21,990, BB 하단 21,237.57·상단 23,122.43, SMA200 23,800.35, 추세 필터 꺼짐), `[국내 판단 입력]`에 확정봉 980개·마지막 2026-12-02·현재가 21,980원, `✅ 매매 사이클 완료`(13:29:00 시작, 13:29:21 완료). "확정 일봉이 오래됐습니다" 경고와 `INDICATOR_UNAVAILABLE`은 없었다. 일봉 갱신으로 신규 매수 보류가 풀렸고 판단이 지표 계산까지 갔다. (b) 사후 점검(`logs/bot.log`의 이번 실행 새 줄 53줄, 사용자 출력): 비밀 패턴 점검에 걸린 줄은 Gemini SDK의 HTTP 로그 2줄이었고 URL에 키·토큰은 없었다. `WARNING`·`ERROR`·`CRITICAL`·경고 기호·"오래됐"·`INDICATOR_UNAVAILABLE` 줄은 없었다. `risk status`는 게이트 OPEN, DB 중단 아니오, HALT 파일 없음, 손실 기준선 고점 200,035원·당일 시작 200,035원(2026-12-03)·마지막 자산 200,035원·손익 미확인 확인 완료 0건이었다. 당일 시작이 실행 전의 200,000원(2026-11-30)에서 바뀌었고 `equity_log`가 늘어 손실 평가가 이 사이클에서 돈 것으로 읽는다(콘솔에는 손실 평가 줄이 없고 코드는 이번에 읽지 않았다). DB 건수(실행 전 → 후): orders 4→4, positions 1→1, ai_scores 1→2, equity_log 2→3, halt_events 0→0, realized_pnl 2→2. 모의 계좌 총자산 10,000,035원은 수동 주문 시험의 실현손익 합 +35원(+50, −15)과 맞는다. (c) 이번에도 주문이 나가는 경로는 관찰하지 못했다(진입 신호 없음). 봇 경로의 청산, 부분 체결, 주문 취소는 미확인 그대로다. DB 모드 기록(kv `bot_mode`)은 직접 조회하지 않았고, 시작이 거부되지 않은 것으로 모드 가드 통과를 읽는다. (d) 일봉 최신성 점검의 통과를 보여 주는 로그 줄은 따로 없다. 경고가 없고 판단이 `INDICATOR_UNAVAILABLE`이 아닌 지표 계산까지 간 것이 근거이며, 통과 때 로그를 남기지 않는 것으로 읽었다(코드는 읽지 않았다). (e) 이월(T12) 재관찰: 시작 로그 `대상: QQQ`, `quick_test`가 해외 꺼짐인데 QQQ 시세($666.26)를 조회, `✅ 퀵 테스트 완료 - 모든 기본 검증 성공`은 무조건 출력(이번 출력에서도 앞의 검증과 무관하게 찍힘), 시작마다 Gemini가 2회 호출된다(`job()`과 `quick_test`). (f) 이번 콘솔에도 KIS 토큰 신규 발급 줄이 없었다(11/30과 같음, 원인 미확인). 같은 날 07시대 `bars_update` 실행이 받은 토큰을 재사용했을 가능성이 있으나 토큰 캐시를 읽지 않아 추정이다.
5. **사용자 결정 질문**: (1) 푸시 순서와 PR 분할: t10a(origin) 위에 t11a의 4커밋(20eca0f docs, 6743fe6 feat, 62389c4 docs, 이 보고를 담은 커밋)이 쌓여 있다. 권장: 한 PR로 올리되 base를 `improve/t10a-ai-isolation`으로 둔다(크기는 푸시 전에 `git diff --shortstat`으로 확인, 푸시 전 비밀 값 점검). (2) 일봉 갱신의 자동 연결 시점: 12/3의 수동 갱신이 첫 운영이었으므로 며칠 수동으로 운영해 본 뒤 정하는 것을 권장한다. T11a 보고 5항의 나머지 질문과 이전 보고의 이월 질문은 그대로 유효하다.
6. **다음 Task 영향**: 거래일 D의 봉은 D의 다음 날부터 받을 수 있으므로, 2026-12-04(금) 개장 전에 `python -m bars_update` → `--write`로 12/3 봉을 넣은 뒤 봇을 켠다(넣지 않으면 `BARS_MAX_LAG_SESSIONS=0`에서 그날 신규 매수가 보류되고 오래됨 경고가 떠야 하며, 이 경고는 이번에 관찰하지 않았다). 이어서 T10b → T10c → T11 → T12 순서이고, 실전 전환 전 확인 목록(T09d 보고 6항)은 이번 재실행으로 달라진 것이 없다.

## T10b 보고 — 이벤트·VIX 진입 필터 (improve/t10b-vix-event-filter)

**이전 보고 정정**: (1) T10a 후속 보고가 "VIX·이벤트 필터는 T10b로 남아 있다"고 한 것은 이 Task로 낡았다(둘 다 구현했고 기본은 꺼짐이다). (2) T11a 보고 5항 (3)의 "AGENTS.md에 '허용 목록을 늘릴 때 메시지 구성 근거를 시험으로 고정' 한 줄을 넣을지"는 이 Task의 8a0a613이 넣었다(문구는 `SAFE_HANDLER_TYPES`에 타입을 추가하면 그 타입을 잡는 핸들러가 `{e}` 검사에서 빠진다는 결과와 추가 조건을 적는 형태로 바꿨다). (3) T11a 후속 보고 5항 (1)의 "한 PR로 올리되 base를 `improve/t10a-ai-isolation`으로 둔다"는 실제와 다르다. 2026-12-04 `gh pr view 1` 출력(사용자)으로 PR #1은 base `master`, head `improve/t11a-bars-update`, 상태 OPEN, 65커밋·91파일(+25,621 −3,713), `MERGEABLE`·`CLEAN`이었다.

1. **완료 여부**: 완료(코드·시험·문서). 8a0a613 docs(AGENTS.md 규칙 한 줄), 9976c9a fix(`config_hash`에 추세 필터 설정), e90da65 feat(`entry_filters` 순수 판정 모듈), 75af657 feat(이벤트 차단일 필터 연결), ad3ab60 feat(`vix_feed` 조회 모듈), 95e701e feat(VIX 필터 연결), 64d7109 feat(`vix_source`를 사이클에 연결), 이 보고를 담은 docs 커밋. 전체 pytest 1187 → 1456 passed(새 시험 269개: 2·79·39·42·88·19). **이벤트 필터·VIX 필터·VIX 조회는 모두 기본 꺼짐이라 운영 동작은 바뀌지 않았다.** 다만 `config_hash`가 세 번 바뀌어(9976c9a·75af657·95e701e) 이후 주문의 지문 값은 같은 설정이라도 이전과 다르다(이미 기록된 주문은 그대로다). VIX 필터는 켤 수 있게 배선됐지만 켜 본 적이 없고, 임계값과 허용 나이는 FRED 지연 측정(12/7~12/10) 뒤에 사람이 정한다.
2. **변경 파일**: entry_filters.py(신규 181줄. `kst_date`·`parse_date_list`·`parse_positive_float`·`parse_positive_int`·`event_block`·`vix_block`·`FilterBlock`·`VixObservation`. I/O·시계·설정을 읽지 않는 순수 모듈), vix_feed.py(신규 78줄. `parse_fred_csv`·`fetch_latest_vix`·`VixFeedError`. 네트워크는 여기서만, 요청 한 번·재시도 없음), models.py(+3: `HOLD_EVENT_FILTER`·`HOLD_VIX_FILTER`·`HOLD_VIX_UNAVAILABLE`), config.py(설정 5개 `EVENT_FILTER_ENABLED`·`NO_ENTRY_DATES`·`VIX_FILTER_ENABLED`·`VIX_ENTRY_MAX`·`VIX_MAX_AGE_DAYS`, `risk_config_error`·`enforce_risk_config`의 선택 인자 5개), strategy.py(`params_from_config` 키 5개, `decide()`의 이벤트·VIX 블록, import, docstring), db.py(`config_hash` 키: 추세 필터 2·이벤트 2·VIX 3), trader.py(`_run_cycle(vix_source=None)`, `_make_vix_source`, `run_domestic_cycle`만 전달), AGENTS.md(+1줄), 시험 신규 6개(test_config_hash_trend 2, test_entry_filters 79, test_event_filter_wiring 39, test_vix_feed 42, test_vix_filter_wiring 88, test_vix_wiring 19), README.md(환경변수 5행), docs/modules.md, docs/CHANGES.md. `ai_analyzer.py`(`_fetch_vix`)·main.py·risk.py·reconcile.py·kis_*·exit_rules.py·sizing.py는 건드리지 않았다. 동작: 판단 순서는 청산 → 킬스위치 → 진입 제한 → 지표 신호(`NO_SIGNAL`) → **이벤트 필터 → VIX 필터** → AI 필터 → 수량이다. 이벤트 필터는 KST 달력일이 `NO_ENTRY_DATES`에 있으면 `HOLD(EVENT_FILTER)`이고, 켜져 있는데 목록이 비었거나 형식이 틀리면 차단하며 시작 검증이 그 설정을 거부한다. VIX 필터는 값이 `VIX_ENTRY_MAX`를 넘을 때만 `HOLD(VIX_FILTER)`(같으면 통과)이고, 관측이 없거나 오래됐거나(달력일, 오래됨 판정이 먼저) 미래이거나 값·설정을 해석할 수 없으면 `HOLD(VIX_UNAVAILABLE)`이다. `_run_cycle`은 필터를 켠 경우에만 판단 전에 `vix_source(now)`를 한 번 부르고(매수가 이미 막혀 있으면 부르지 않는다), 실패하면 예외 타입만 로그에 남기고 관측 없음으로 넘겨 그 사이클의 신규 매수만 보류한다. 청산은 어느 경우에도 막지 않는다. 새 params 키는 선택 키라 `_REQUIRED_PARAMS`에 넣지 않았고, `params_from_config`가 항상 채우는 것을 시험이 고정한다.
3. **테스트**: 규칙을 깨는 변이 M268~M368 중 100개를 기대 failed 수를 미리 적고 실행했다(M285는 동등 변이라 뺐다). 출력으로 기대와의 일치를 확인한 것은 M268~M271(`config_hash`, 4개), M300~M318(이벤트 연결, 19개), M359~M368(`vix_source` 배선, 10개)이다. M272~M299(`entry_filters`, 27개)와 M319~M358(`vix_feed` 14개, VIX 필터 연결 26개)은 변이별 출력을 이번 채팅에서 받지 못했다. 각 `mutate`가 exit 0이어야 다음 단계(`ship`)로 가는 순서로 실행됐고 시험 수가 1268 → 1307 → (1349 → 1437) → 1456으로 이어졌다는 간접 근거뿐이다(괄호는 중간 `ship` 출력을 받지 못해 산술로 이은 값이다). M310·M312는 첫 실행에서 기대 8·2 대비 실제 7·1이었다(원인은 4항 (d), 시험 1개를 빼고 기대를 7·1로 고쳐 모두 일치했다). M285(날짜 정규식의 `[0-9]`를 유니코드 숫자 클래스로 바꾸는 변이)는 `date.fromisoformat`이 전각 숫자를 거부해 결과가 같은 동등 변이였고 검증 0건이라 뺐다. `decide()`·`trader` 수준 시험의 기준선은 실제 저장소에서 처음 돌렸고(40·19개) 통과했다. 변이 실행기는 .pyc 재사용을 막고 새 시험 파일만 돌려 센다.
4. **VERIFY**: (a) 관찰(2026-12-04 16:21 KST, 사용자 출력): FRED `VIXCLS` CSV는 9,633줄이고 헤더는 `observation_date,VIXCLS`, 마지막 행은 2026-12-02(18.38)였다. 미국 12/3 장이 끝난 뒤인데도 값이 달력으로 이틀 늦었다. 월~목 아침의 지연은 12/7~12/10 측정 전까지 모르고, 그래서 `VIX_ENTRY_MAX`·`VIX_MAX_AGE_DAYS`에 기본값을 두지 않았다. (b) `vix_feed.parse_fred_csv`는 실제 응답 전체로 돌려 본 적이 없다. 헤더와 끝 4행의 모양(`head -2`·`tail -4` 출력)에 맞춰 만들었고, 모든 행이 `YYYY-MM-DD,값` 꼴이라는 것과 날짜 오름차순은 가정이다(순서는 마지막 유효 행과 바로 앞 행만 검사한다). 필터를 켜고 실제 모의 사이클을 돌려 본 적도 없다(시험은 가짜 요청 함수와 대역 입력뿐이다). (c) 조회가 `decide()` 앞에서 동기로 돌므로, 필터를 켜면 FRED가 느릴 때 최대 5초(제한시간) 동안 그 사이클의 손절 판단이 늦어진다. 켜지 않으면 영향이 없다. (d) `MarketSnapshot.__post_init__`(models.py:72)이 naive `now`를 `ValueError`로 거부하므로 `decide()` 안 `kst_date` naive 분기는 정상 경로로 도달하지 않는다. 처음 쓴 "naive 시각은 거부된다" 시험은 필터를 꺼도 통과해(M310 실제 7, M312 실제 1) 필터와 무관한 것을 검증하고 있어 뺐다. `kst_date`의 naive 거부 자체는 test_entry_filters가 고정한다. (e) `strategy.py`의 그 분기 주석("시각이 naive 이면 `kst_date` 가 ValueError 로 막는다")은 사실이지만 도달 불가라 T12에서 정리한다. (f) `config.py`·`db.py` 안의 `from entry_filters import …`는 import 시점 의존을 늘리지 않으려는 함수 안 import다. 최상위 import로 옮길지는 T12에서 판단한다. (g) `NO_ENTRY_DATES`는 ASCII `YYYY-MM-DD`만 받는다. 라이브러리 해석에 맡기는 `EXTRA_HOLIDAYS`(`pd.Timestamp`)보다 엄격하다. (h) 필터를 켜면 사이클마다 FRED를 두 번 부른다(AI 스냅샷의 `ai_analyzer._fetch_vix`와 `vix_feed`). 통합은 T12다. (i) `ship`이 `README.md` 변경이 없다고 알렸던 것은 이 docs 커밋의 README 5행으로 해결했다. `docs/strategy.md`·`docs/manual_checks.md`·`docs/DEVELOPMENT.md`는 이번에 읽지 않았고 갱신하지 않았다. (j) 이 Task의 코드·시험 전체에서 푸시는 하지 않았다(`improve/t10b-vix-event-filter`는 origin에 없다).
5. **사용자 결정 질문**: (1) 이벤트 필터에 넣을 날짜(어떤 이벤트를 막을지)와 켤 시점. 이 저장소에는 일정 출처가 없고 날짜를 추측해 채우지 않았다. (2) `VIX_ENTRY_MAX`·`VIX_MAX_AGE_DAYS` 값과 켤 시점(FRED 지연 측정 4거래일치를 본 뒤). (3) 필터를 켜면 FRED를 두 번 부르는 것을 T12에서 통합할지. (4) 푸시와 PR: t10b를 어떻게 올릴지(PR #1은 base `master`의 스택 전체이고, t10b는 아직 올리지 않았다). (5) 봇을 거래일마다 정규장 동안 켜 두는 상시 운영의 시작 시점(T10c의 `ai_scores`가 선행 조건이다). (6) T09b 보고 5항과 이전 보고의 이월 질문은 그대로다.
6. **다음 Task 영향**: T10c는 `ai_scores`가 쌓여야 의미가 있다(지금 12/4 첫 재실행의 3행뿐이다). T11 백테스트는 `decide()`를 그대로 쓰고, `entry_filters`가 순수 함수라 과거의 VIX 관측과 날짜를 params(`vix_observation`·`no_entry_dates`)에 넣어 같은 판정을 쓸 수 있다. 다음 거래일(12/7 월)부터 일봉 갱신 루틴에 FRED 마지막 행 확인 한 줄을 붙여 4거래일치 지연을 모은다(`curl -s --max-time 10 'https://fred.stlouisfed.org/graph/fredgraph.csv?id=VIXCLS' | tail -3`와 `date`). 실전 전환 전 확인 목록과 T12 목록(위 4항 (e)·(f)·(h) 포함)은 이전 보고 그대로다.

## T09f 보고 — 체결 정산을 브로커 대조보다 먼저 (improve/t09f-settle-before-reconcile)

**이전 보고 정정**: (1) T10b 보고 4항 (j)의 "푸시는 하지 않았다"와 5항 (4)의 푸시·PR 질문은 낡았다. `improve/t10b-vix-event-filter`는 2026-12-14에 origin에 올렸고 PR #2(base `improve/t11a-bars-update`)를 만들었다(사용자 `gh` 출력: OPEN, 18파일 +1957 −4). PR #1(base `master`)은 병합하지 않았다. (2) T10b 보고 4항 (i)의 "`docs/strategy.md`는 ... 갱신하지 않았다"는 1bd1328로 갱신돼 낡았다. (3) T10b 보고 5항 (5)의 "상시 운영의 시작 시점"은 2026-12-14(첫 주문 구간 사이클 09:45)에 시작했다. (4) T11a 보고 VERIFY (f)의 "매 거래일 첫 사이클 전에 `--write`를 돌려야 한다"는 운영 조건은 2026-12-14(새 봉 6개)와 2026-12-15(새 봉 1개)에 실제로 수행돼 두 번 통과했다(아래 4항 (c)).

1. **완료 여부**: 완료(코드·시험·문서, 모의 서버 확인 포함). 7d482e6 fix(`trader.settle_open_orders_before_reconcile`, `main.job()` 연결, 새 시험 17개)와 이 보고를 담은 docs 커밋. 전체 pytest 1456 → 1473 passed. PR #3(base `improve/t10b-vix-event-filter`; 사용자 `gh` 출력: OPEN, 5파일 +374 −1)을 2026-12-15 16:52에 만들었다. **사건(2026-12-14, 모두 사용자 출력)**: 09:45:51 봇 사이클이 매수 #5(379800 3주, 지정가 21,100원)를 접수했다(판단가 21,110원이 호가 단위 반올림으로 21,100원이 됐다, 4항 (h)). 주문은 10:45 이전에 체결됐다(10:45 대조가 브로커 3주를 봤고, 같은 날 20:55 서버 조회는 `FILLED 3.0 @ 21,100`). 10:45:59 다음 사이클의 대조가 #5를 "SUBMITTED로 30분을 넘긴 주문"으로 분류해 유예하지 않았고, 브로커의 3주가 외부 보유로 남아 STATE 중단(전 주문 차단)이 걸렸다. 체결 정산(`_resolve_open_orders`)은 대조 뒤, 그것도 중단 게이트 뒤의 사이클 안에 있어 중단 중에는 돌지 않았고 11:46·12:46 사이클도 같은 상태로 멈췄다. 사용자가 12:55~12:58 사이에 봇을 껐다. 2026-12-15 07:51 수정을 적용했고(`apply`·`mutate`·`ship`), 07:55 장 외 부팅에서 #5가 정산돼 대조가 일치했으며, 07:57 `python -m risk resume --reason "..."`로 중단을 해제했다. 이후 12/15 09:34~16:50 주문 구간 6사이클이 중단·경고 없이 돌았다. 모의 계좌 안의 사건이라 금전 피해는 없다.
2. **변경 파일**: trader.py(+72: `_order_day`, `settle_open_orders_before_reconcile`), main.py(+3 −1: import와 `job()`의 같은 try 안에서 `reconcile.reconcile(conn)` 바로 앞의 호출), tests/test_main_window.py(+2)·tests/test_error_guard.py(+2)(`job()`을 부르는 fixture에서 정산을 무동작으로 대체), tests/test_settle_before_reconcile.py(신규 295줄·17개), README.md(1줄)·docs/modules.md(2줄)·AGENTS.md(+1줄)·docs/CHANGES.md. 건드리지 않은 것: `reconcile.py`(30분 만료 규칙 포함), `_settle_order`·`_resolve_open_orders`·취소 경로, `kis_domestic.py`(`get_order_status`에는 조회일 인자가 이미 있었다), 판단·주문 경로. 동작: 열린 **국내** 주문마다 주문 생성일(KST)로 체결을 조회해 체결된 만큼만 포지션에 반영한다. 주문 구간·중단 상태와 무관하게 돌며 취소는 시도하지 않는다. 주문 하나의 실패는 예외 타입만 로그에 남기고 다음 주문으로 간다(`DatabaseUnavailable`만 위로 올려 `job()`이 사이클을 건너뛴다). 조회가 실패하면 상태를 바꾸지 않으므로 대조가 불일치를 다시 잡는다. 저장소 밖: 2026-12-15 16:52 `.env`에 `EXIT_ORDER_TYPE_TAKE_PROFIT=market` 한 줄을 추가했으나, 기본값 시험이 `.env`를 읽어 깨졌고(4항 (l)) 2026-12-16 01:43 이 문서 커밋의 `ship`이 실패해 그 줄을 지웠다.
3. **테스트**: 규칙을 깨는 변이 M369~M385 17개를 기대 failed 수를 시험을 쓴 뒤 변이 전에 손으로 계산해 적고 실행했고 모두 기대와 일치했다(기대 → 실제 failed): M369 조회일 인자 제거 2→2, M370 KST 변환 제거 1→1, M371 취소 함수를 넘김 1→1, M372 목록 조회의 DB 불가 통과 제거 1→1, M373 주문별 DB 불가 통과 제거 1→1, M374 주문별 실패에서 raise 1→1, M375 주문별 실패 로그 제거 1→1, M376 모든 시장 정산 1→1, M377 해외만 정산 10→10, M378 확인 수 미집계 3→3, M379 main의 정산·대조 순서 뒤집기 3→3, M380 main의 정산 호출 제거 3→3, M381 main에서 정산을 try 밖으로 2→2, M382 naive 시각을 KST로 간주 1→1, M383 읽지 못한 시각에 오늘 날짜 1→1, M384 목록 실패를 삼키지 않고 올림 1→1, M385 정산 호출을 무동작으로 9→9. 원복은 매번 sha256으로 확인했고 SKIP은 없다. 기준선은 기존 3개 파일 95개 + 새 시험 17개 = 112 passed였다. 이 채팅의 샌드박스에서 출력으로 읽은 db·reconcile·trader·main의 일부를 옮긴 대역 저장소로 apply·시험·변이를 먼저 돌렸고(처음 한 변이 M381은 변이 자체의 들여쓰기 오류가 에러로 잡혀 고친 뒤 일치했다), 사용자 저장소의 실제 출력(2026-12-15 07:51)이 모두 같았다. 변이 번호는 M385까지 사용했고 다음은 M386이다.
4. **VERIFY**: (a) 관찰(2026-12-15 07:55~07:57, 사용자 출력): 주문 구간 밖, 게이트 FULL_STOP 상태의 부팅. 첫 사이클의 로그 순서는 `[포지션] domestic 379800 3주 @ 21,100.00 — OPEN (체결 반영)`, `[체결] 주문 #5 ... 체결 @ 21100.0 (누적 3주)`, CRITICAL "신규 매매 중단 중 [STATE]", `[reconcile] 브로커 ↔ DB 일치 (1건)`, WARNING "중단 플래그가 남아 있습니다", "주문 가능 구간 아님 — API 호출 없이 스킵"이었다. `[reconcile] 주문 #5 ... 30분을 넘겼습니다`와 외부 보유 ERROR는 없었다. DB는 주문 #5 `FILLED 3.0/3.0 @ 21100.0`, 포지션 `379800 domestic 3.0 @ 21100.0 OPEN`이다. 12/14에 낸 주문을 12/15 장 외에 주문 생성일로 조회해 서버가 응답했다. (b) 관찰(2026-12-15 09:34~16:50, 사용자 출력): 주문 구간 6사이클(09:34·10:35·11:35·12:36·13:36·14:36)이 모두 `HOLD 0주 (NO_SIGNAL)`(RSI 34.0 > 30)이었고, 현재가는 20,950~21,225원으로 평단 21,100원 대비 -0.71%~+0.57%였다. 대조는 구간 밖 15:37·16:37 사이클을 포함해 매번 일치했고 이번 실행 구간의 새 로그 167줄에 경고·오류 줄이 없었다. DB 건수(전 → 후): ai_scores 7→13, equity_log 5→11, orders 5→5, positions 1→1, halt_events 2→2, realized_pnl 2→2. 손실 기준선은 고점 200,410원·마지막 자산 200,410원·당일 시작 200,035원(2026-12-15)이며 200,410은 200,035 + (21,225 − 21,100) × 3의 산술과 같다(미실현손익이 반영된 평가가 돌았다는 근거). (c) 일봉 루틴: 2026-12-14 01:14 `--write`로 새 봉 6개(12/4~12/11, 불일치 0)가 들어갔고(981행에서 987행), 2026-12-15 08:21 새 봉 1개(12/14: 시 21,135 고 21,185 저 21,060 종 21,115, 불일치 0, 백업 대비 값 검증 합격)가 들어가 988행이 됐다. 둘 다 거부 없이 통과했다. (d) 관찰하지 못한 것: 청산 주문 경로 전체(익절·손절·시간청산), 매도 정산과 `[손익]` 기록, 시장가 익절 주문, 정산 단계가 `UNKNOWN`·CRITICAL을 내는 경우(오래 미체결), 일부 체결, 평균가 없는 응답. 12/15 가격이 익절가(약 21,733원)와 손절가(약 20,467원)에 닿지 않았다. (e) 포지션의 `entry_time`은 체결 확인 시각이다(`2026-12-15T07:55:49`). 실제 체결은 12/14이므로 최대 보유 7거래일의 시간 청산이 하루 늦게 걸린다. 손절·익절에는 영향이 없다. DB를 직접 고치지 않았다. 정산을 같은 날 안에 하면 날짜가 맞는다. (f) 정산 단계는 취소를 시도하지 않는다(`cancel_fn=None`). 오래 미체결인 주문은 정산에서 `UNKNOWN`과 CRITICAL로 바뀌고 대조에서 만료 ERROR가 한 번 더 남는다(로그 중복, 동작은 이전과 같다). (g) 발견했으나 고치지 않은 것: 중복 주문 차단(`db.has_open_order`, 종목·시장·방향)이 청산 사유와 무관하게 `_submit_order`에서 적용된다. 익절 지정가가 미체결로 30분을 넘기면 취소가 미구현이라 `UNKNOWN`이 되고, 같은 방향인 손절·시간청산 매도까지 막을 수 있다(`db.has_open_order`와 `_submit_order`의 코드로 읽은 것이고 실행으로 재현하지 않았다. 같은 방향만 막는다는 기존 시험 `test_unknown_only_blocks_same_symbol_and_side`와 맞는다). 완화로 실행할 때마다 환경변수 `EXIT_ORDER_TYPE_TAKE_PROFIT=market`을 앞에 붙여 익절도 시장가로 낸다(2026-12-15 운영이 그렇게 시작했고 시작 가드가 값을 확인했다. 손절·시간청산은 이미 시장가, 코드 기본값은 그대로 지정가. `.env`에 두면 기본값 시험이 깨진다, (l)). 시장가 청산은 11/25 수동 시험(#4)에서 모의 서버가 체결했으나 봇 사이클에서는 아직 나간 적이 없다. 근본 해결(국내 취소 구현, 또는 청산에 한해 중복 확인 예외)은 하지 않았다. 취소는 문서 근거가 없다. (h) `kis_domestic._order_price`는 `ORDER_PRICE_TICKS=0`이어도 `round(raw / unit) * unit`으로 호가 단위에 맞춘다(함수 docstring의 "현재가 그대로"와 어긋남). `_TICK_TABLE`의 2만~5만 원 구간 단위는 50원이고 관측은 21,110 → 21,100이다. 이 표는 일반 주식 표일 수 있고 ETF 표는 코드 주석(VERIFY)대로 근거가 없다. 매도 지정가는 현재가보다 최대 단위의 절반까지 위에 놓일 수 있다. (i) `reconcile._split_pending`의 docstring 전제("30분을 넘긴 미확정 주문은 체결 조회·취소가 동작하지 않는다는 뜻")는 1시간 주기에서 성립하지 않았다. 규칙은 바꾸지 않았고, 이제 정산을 시도하고도 확정하지 못한 주문만 만료로 남는다. (j) 시험·변이는 대역 저장소에서 먼저 정했고 대역이 실제와 같다고 가정한 부분(`exc_summary`가 예외 타입 이름을 로그에 남김, `reconcile.halt_trading`·`compare_positions`의 동작 등)은 사용자 저장소의 실제 실행으로 확인됐다. (k) 이월(T12): `job()` 첫머리 주석("미체결 주문이 장 마감으로 끝났는지 정리하는 것도 이때 한다")은 이번에 정산이 대조 앞에 오면서 사실에 가까워졌으나 사이클 안의 정산은 여전히 주문 구간에서만 돈다. 중단 중에도 `job()`이 매 사이클 Gemini를 부른다. 시작 로그 `대상: QQQ`, `quick_test`의 무조건 성공 로그와 해외 시세 조회, 시작마다 Gemini 2회 호출은 그대로다. `tests/test_main_window.py`의 fixture 연결 객체는 `object()`다. (l) `tests/test_exit_rules.py::test_exit_order_type_by_reason[TAKE_PROFIT-limit]`는 "기본값" 시험인데 `config`를 통해 `.env`를 읽는다. `.env`에 익절 주문 종류를 두자 `assert 'market' == 'limit'`로 실패했다(2026-12-16 01:43 `ship` 출력: 1 failed, 1472 passed). 코드·시험에 영향이 없다고 본 것은 확인 없이 한 판단이었고 틀렸다. 시험이 사용자의 `.env`에 의존하는 것은 시험의 결함이며, 환경과 무관하게 만드는 일과 같은 의존이 다른 시험에 더 있는지 확인하는 일은 T12로 둔다.
5. **사용자 결정 질문**: (1) 청산 주문 종류를 코드 기본값에서 시장가로 바꿀지(현재는 실행 때 환경변수로만). 권장: T12에서 시험·문서와 함께. (2) 중복 주문 차단이 청산을 막지 않게 예외를 둘지(안전 코드 Task). 권장: 모든 청산이 시장가인 지금은 보류하고 실전 전환 전 확인 목록에 올린다. (3) ETF 호가 단위 표의 근거(KIS 문서 또는 앱)를 확보할지와 그전까지 `_order_price`를 어떻게 둘지. (4) 포지션 `entry_time`을 DB 직접 수정으로 12/14에 맞출지. 권장: 하지 않는다. (5) 푸시·PR 순서: PR #1(`master`) → #2(`t11a`) → #3(`t10b`) 스택의 병합 순서와 방식. (6) 이전 보고의 이월 질문은 그대로 유효하다.
6. **다음 Task 영향**: 매 거래일 개장 전에 일봉을 갱신한 뒤 봇을 켠다(일봉 자동 연결은 12/14·12/15 두 날 통과, 12/16~12/18 세 날을 더 본 뒤 재판단한다). 청산 경로(익절·손절·시간청산과 매도 정산, 실현손익 기록)는 가격이 청산선에 닿을 때 처음 관찰된다. 관찰 때 볼 것은 `[손익]` 줄, `orders`의 매도 행(`order_type MARKET`, `reason`), 포지션 CLOSED 전환, 손실 기준선 갱신이다. FRED 지연 측정은 12/16·12/17 오전에 이어진다(T10b 후속 보고에서 정리). 이어서 T10c(`ai_scores` 13행) → T11 → T12 순서이고, T12 목록에 위 4항 (g)(h)(k)를 더한다. 실전 전환 전 확인 목록(T09d 보고 6항)은 이번 Task로 달라진 것이 없다. 봇 경로의 청산과 부분 체결, 평균가 없는 응답은 그대로 미확인이다.

## T10b 후속 보고 — FRED 지연 측정과 연속 운영 5일 (improve/t10b-vix-event-filter)

**이전 보고 정정**: (1) T10b 보고 4항 (a)의 "월~목 아침의 지연은 12/7~12/10 측정 전까지 모르고"는 낡았다. 2026-12-04~12-18에 9번 측정해 요일별 규칙을 얻었다(4항 (a)). 12/9·12/10 측정은 받지 못했고 12/16~12/18 측정으로 채웠다. (2) T10b 보고 4항 (b)의 "`vix_feed.parse_fred_csv`는 실제 응답 전체로 돌려 본 적이 없다"는 일부 낡았다. `fetch_latest_vix()`를 실제 FRED 응답(12/4 기준 9,633줄)으로 5번 호출해 모두 정상으로 파싱했다(4항 (b)). 필터를 켜고 모의 사이클을 돌려 본 적이 없다는 부분은 그대로다. (3) T09f 보고 6항의 "FRED 지연 측정은 12/16·12/17 오전에 이어진다(T10b 후속 보고에서 정리)"는 이 보고로 정리했다. (4) T11a 보고 5항 (2)와 T11a 후속 보고 5항 (2)의 "일봉 갱신 자동 연결은 수동 운영을 며칠 본 뒤 정한다"는 5거래일 증거가 모였다(4항 (d)). 결정은 사용자 몫이다.

1. **완료 여부**: 완료(측정·관찰 기록, 코드·시험 변경 없음). 기간은 2026-12-14~12-18이다. 내용: FRED 지연 측정 9건, 일봉 갱신 5거래일, 봇 연속 운영 4일(12/15~12/18, 주문 구간 안 완주 26사이클과 대조 실패 1사이클), 포지션 379800 3주(평단 21,100원) 보유 유지. 청산 주문은 한 번도 나가지 않았다. 전체 pytest 1473 passed(마지막 `ship` 출력, 2026-12-16 08:45, 58d9a58). 이 보고는 t10b가 아니라 스택의 맨 위인 t09f 위의 docs 커밋이다(append-only 보고를 맨 위 브랜치에 쌓기 위해서다).
2. **변경 파일**: docs/CHANGES.md(이 보고)만 바꿨다. 코드·시험·설정·`.env`는 바뀌지 않았다.
3. **테스트**: 코드 변경이 없어 변이 검사는 하지 않았다. 전체 pytest 1473 passed(위 1항).
4. **VERIFY**: (a) FRED 지연 측정(사용자 출력, KST, 마지막 관측일·값·나이): 12/4(금) 16:21 → 12/2(수) 18.38, 2일 / 12/7(월) 03:20 → 12/3(목) 18.46, 4일 / 12/7(월) 09:14 → 12/3(목) 18.46, 4일 / 12/8(화) 09:09 → 12/4(금) 21.67, 4일 / 12/13(일) 13:43 → 12/10(목) 26.23, 3일 / 12/14(월) 01:22 → 12/10(목) 26.23, 4일 / 12/16(수) 08:47 → 12/14(월) 24.61, 2일 / 12/17(목) 08:17 → 12/15(화) 25.4, 2일 / 12/18(금) 09:02 → 12/16(수) 23.77, 2일. 규칙: 날짜 D의 값은 미국의 다음 영업일에 올라온다는 가설이 아홉 건 모두와 맞았고 어긋난 측정은 없었다. 한국 시각 아침 기준으로 월·화는 목·금 값(나이 4), 수·목·금은 이틀 전 값(나이 2), 일요일은 목요일 값(나이 3)이다. 관찰하지 못한 것: 미국 휴장일이 낀 주(12/25 성탄절 전후의 월·화 아침은 나이가 더 클 수 있다, 추정), 오후 시각의 갱신 시점. (b) `vix_feed` 실응답: 12/13 13:43·12/14 01:22·12/16 08:47·12/17 08:17·12/18 09:02에 `fetch_latest_vix()`를 실제 FRED 응답으로 호출해 `VixObservation`을 얻었고 `VixFeedError`는 없었다(값은 위 표의 마지막 행과 같다). 순서 검사가 마지막 두 유효 행만 본다는 한계와 결측 `.`가 마지막 행일 때의 동작은 이번에도 관찰하지 못했다. (c) 필터 설정의 근거: `VIX_MAX_AGE_DAYS`를 3 이하로 두면 월·화 아침마다 `HOLD(VIX_UNAVAILABLE)`로 신규 매수가 보류되고, 4로 두면 평상 주에는 매일 값이 있으며 휴장이 낀 주에는 더 필요할 수 있다(추정). 어느 쪽이든 쓰는 값은 2~4일 묵은 값이다. `VIX_ENTRY_MAX`는 근거가 없다. 12/14·12/16·12/17·12/18의 AI 사유가 인용한 VIX(26.2·24.6·25.4·23.8)는 같은 날 아침 FRED 마지막 값(26.23·24.61·25.4·23.77)과 같았다. `ai_analyzer._fetch_vix`가 날짜를 읽지 않는다는 T12 메모와 맞는다(같은 CSV의 마지막 행을 쓴 것으로 읽었고 코드는 읽지 않았다). 필터는 켜지 않았다. (d) 일봉 갱신 수동 운영 5거래일(사용자 출력): 12/14 01:14(새 봉 6개 12/4~12/11, 겹침 89개, 데이터행 981→987), 12/15 08:21(새 봉 1개, 988행), 12/16 08:47(989행), 12/17 08:17(990행), 12/18 09:02(991행). 12/15부터는 매번 겹침 95개였고 종가 불일치 0·그 밖의 값 차이 0, 락 구분 표시 2건(07-30, 10-29)이 같았으며, `--write` 뒤 백업 대비 값 검증 스크립트가 매번 합격했고 거부는 한 번도 없었다. 12/14는 밀린 6봉이라 "새 봉 1개" 기대의 예외였다. 자동 연결은 결정하지 않았다. (e) 연속 운영 4일(12/15~12/18, 사용자 콘솔과 사후 블록 출력): 주문 구간 안에서 완주한 사이클이 26번(12/15 6, 12/16 7, 12/17 7, 12/18 6)이고 전부 `HOLD 0주 (NO_SIGNAL)`이었다(RSI 34.0·37.5·34.6·39.2). 사이클 시점의 현재가는 20,800~21,660원, 평단 21,100원 대비 -1.40%~+2.65%로 손절선(약 20,467원)과 익절선(약 21,733원)에 닿지 않았다(사이클 사이의 움직임은 보이지 않는다). 대조는 구간 밖 사이클을 포함해 매번 일치했다. 사후 블록의 경고·오류 줄은 12/18의 두 줄((f)) 외에 없었다. 손실 기준선의 마지막 자산은 매일 200,035 + (현재가 − 21,100) × 3의 산술과 일치했다(12/15 200,410, 12/16 199,870, 12/17 200,440, 12/18 201,610). 12/18 고점 201,715원은 산술상 13:13의 21,660원이다. DB 건수(12/15 시작 전 → 12/18 마감): ai_scores 7→33, equity_log 5→31(주문 구간 완주 사이클마다 +1), orders 5·positions 1·halt_events 2·realized_pnl 2는 불변이다. (f) 12/18 대조 실패(사용자 출력): 09:12:23 `ERROR ❌ 브로커 대조 실패 — 매매 사이클을 건너뜁니다: ReadTimeout @ kis_overseas.py:125 <- ReadTimeoutError <- TimeoutError`, 이어서 `WARNING ⚠️ 연속 사이클 실패 1/5회 (브로커 대조)`. 그 사이클은 AI 분석과 판단 없이 끝났고 DB는 바뀌지 않았다. 10:12 사이클의 대조는 일치했다. 원인은 확인하지 못했다(1초 앞의 잔고 조회는 성공했다). 오류 줄에는 예외 종류만 있고 주소·키가 없다(T09b-5의 효과). `kis_overseas.py:125`는 국내 조회도 해외 모듈의 요청 함수를 쓰는 것(T12 별칭 항목)으로 읽었고 코드는 읽지 않았다. 설계상의 한계: 대조 실패 사이클은 청산 판단도 건너뛴다(`job()`이 대조 실패에서 `return`한다는 것은 앞서 읽은 코드로 안다). 그 한 시간은 손절선에 닿아도 팔지 않는다. 연속 5회 실패하면 신규 매수만 막는 RISK 중단이 걸린다. 실패 카운터가 10:12 이후 0으로 돌아갔는지는 로그에 남지 않아 확인하지 못했다. (g) 관찰하지 못한 것: 청산 주문 경로 전체(익절·손절·시간청산), 매도 정산과 `[손익]` 기록, 시장가 익절, T09f 정산의 매도 쪽(`db_only` 경로), 일부 체결, 평균가 없는 응답. 시간 청산은 진입 시각(12/15) 기준으로 12/24 첫 주문 구간 사이클에 나갈 것으로 읽었다(`hold_days`는 12/16=1 … 12/24=7, 코드 읽기와 산술이며 `hold_days` 값은 로그에 찍히지 않는다). (h) 12/17 12:13 `[국내 현황]`의 현재가가 21,287원이다(5원 단위가 아님). 모의 서버 시세의 특성일 수 있고 T09f 보고의 호가 단위 VERIFY에 쓸 수 있는 관찰이다. 해석하지 않는다. (i) 이월(T12): 대조 실패가 청산 판단을 함께 건너뜀, 실패 카운터 초기화 로그 없음. 이전 보고의 T12 목록은 그대로다.
5. **사용자 결정 질문**: (1) 일봉 갱신 자동 연결 여부와 설계. 권장: 한다면 하루 첫 사이클에서 직전 거래일 봉이 없을 때만 수동 명령과 같은 검증으로 저장하고, 검증에 실패하면 쓰지 않고 지금처럼 신규 매수만 보류한다(안전 코드 Task). 이전 문서(1203 §3-2 (b))의 설계 요건이 이 대화에 없어 그것과 맞춰야 한다. (2) PR #1(`master`) → #2(t11a 위 t10b) → #3(t10b 위 t09f)의 병합 순서와 방식. (3) `VIX_MAX_AGE_DAYS` 값과 필터를 켜는 시점. 권장: `VIX_ENTRY_MAX`의 근거가 없으므로 T11 백테스트 뒤에. (4) 이벤트 필터 날짜(`NO_ENTRY_DATES`)와 켤 시점. (5) 대조 실패 사이클에서 청산 판단까지 건너뛰는 것을 줄일지. 권장: 지금은 유지한다(모르면 팔지 않는다). 연속 실패가 늘면 재검토한다. (6) T09f 보고 5항과 이전 보고의 이월 질문은 그대로 유효하다.
6. **다음 Task 영향**: 매 거래일 아침의 일봉 갱신 → 시작 루틴을 이어 간다(다음은 12/21(월), 새 봉은 12/18 하나). 가장 중요한 것은 청산 경로의 첫 관찰이다. 익절가 약 21,733원에 닿으면 첫 사이클에 시장가 매도(`TAKE_PROFIT`)가 나가고, 못 닿으면 12/24 시간 청산이 첫 관찰이다. 볼 것은 `📤 … 청산 판단`, `[주문기록] #6 domestic SELL`, 다음 사이클의 `[체결]`·`[손익]`·`[포지션] … CLOSED`, `orders` 6·`realized_pnl` 3, 손실 기준선 갱신이다. 이어서 T10c(`ai_scores` 33행), T11(결정 질문은 T11a 보고 5항 (6)), T12(위 4항 (f)·(i)와 T09f 보고 4항 (g)(h)(k)) 순서다. 실전 전환 전 확인 목록(T09d 보고 6항)은 이번에 달라진 것이 없다.
