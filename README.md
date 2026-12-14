# 📈 증시 & 섹터 레이더 · 모의투자 대시보드 (Market Radar)

GitHub Actions 자동 시세 수집과 GitHub Contents API(`trades.json`) 동기화를 결합한 **정적 웹 기반 증시 모니터링 및 모의투자 대시보드**입니다.

- **라이브 대시보드:** https://12junghoon-eng.github.io/market-radar/

---

## ✨ 주요 기능

1. **매크로 나침반 & 주요 지표 자동 갱신**
   - KOSPI, KOSDAQ, S&P 500, NASDAQ, 미국채 10년물, 원/달러 환율, 금·은·구리·WTI 원유 시세를 주기적으로 수집해 표시합니다.
2. **시간대별 장중 흐름 추이 차트**
   - 한국장(09:00–16:00 KST) 및 미국장(22:00–07:00 KST) 운영 시간대에 1시간 간격으로 핵심 지수·환율·유가 스냅샷을 누적(`history`)하여 SVG 라인 차트로 시각화합니다.
3. **고정 관심 섹터 바구니 & 실시간 모멘텀 순위**
   - 4개 핵심 테마(`AI 반도체·HBM`, `국산 AI 반도체·온디바이스`, `항공·운송·유가 수혜`, `코스닥 소부장·로봇`)의 대표 티커 1일·5일 수익률을 기반으로 모멘텀 점수와 순위를 자동 산출하고 최신 관련 뉴스 헤드라인을 수집합니다.
4. **2인 모의투자 & 시장 스냅샷 기록**
   - PC와 모바일 어디서든 GitHub Personal Access Token(Fine-grained PAT) 연동을 통해 `trades.json`에 매매 내역을 실시간 커밋·동기화합니다.
   - 체결 순간의 주가, 원/달러 환율, 주요 지수, 연관 섹터 뉴스 요약, 개인 매매 메모가 스냅샷으로 영구 저장되며 두 계좌의 수익률 대결 현황을 실시간으로 비교할 수 있습니다.

---

## 📁 프로젝트 구조

```text
market-radar/
├── .github/
│   └── workflows/
│       └── update-market.yml   # GitHub Actions 1시간 주기 시세 수집 워크플로우
├── scripts/
│   └── fetch_market.py         # yfinance 기반 시세·모멘텀 점수·뉴스 수집 스크립트
├── data.json                   # 자동 갱신되는 최신 시세 및 시간대별 히스토리 데이터
├── trades.json                 # 계좌 잔고, 보유 종목, 매매 스냅샷 DB
├── index.html                  # 반응형 웹 대시보드 (PC / 모바일 지원)
└── README.md                   # 프로젝트 안내 문서
