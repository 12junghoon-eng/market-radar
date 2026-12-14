import json
from datetime import datetime, timezone, timedelta
import yfinance as yf

TICKERS = [
    {"symbol": "^KS11", "label": "KOSPI", "region": "KR", "unit": "", "decimals": 2},
    {"symbol": "^KQ11", "label": "KOSDAQ", "region": "KR", "unit": "", "decimals": 2},
    {"symbol": "^GSPC", "label": "S&P 500", "region": "US", "unit": "", "decimals": 2},
    {"symbol": "^IXIC", "label": "NASDAQ", "region": "US", "unit": "", "decimals": 2},
    {"symbol": "^TNX", "label": "미국채 10년물", "region": "MACRO", "unit": "%", "decimals": 4},
    {"symbol": "KRW=X", "label": "원/달러 환율", "region": "FX", "unit": "원", "decimals": 2},
    {"symbol": "GC=F", "label": "국제 금 (Gold)", "region": "CMDTY", "unit": "$", "decimals": 2, "prefix": True},
    {"symbol": "SI=F", "label": "국제 은 (Silver)", "region": "CMDTY", "unit": "$", "decimals": 2, "prefix": True},
    {"symbol": "HG=F", "label": "구리 (Copper)", "region": "CMDTY", "unit": "$", "decimals": 2, "prefix": True},
    {"symbol": "CL=F", "label": "WTI 원유", "region": "CMDTY", "unit": "$", "decimals": 2, "prefix": True},
]

WATCHLIST = [
    {"id": "000660.KS", "name": "SK하이닉스", "market": "KR", "sector": "AI 반도체·HBM"},
    {"id": "005930.KS", "name": "삼성전자", "market": "KR", "sector": "AI 반도체·NPU"},
    {"id": "399720.KQ", "name": "가온칩스", "market": "KR", "sector": "AI 반도체·ASIC"},
    {"id": "346010.KQ", "name": "큐알티", "market": "KR", "sector": "국산 AI 반도체"},
    {"id": "003490.KS", "name": "대한항공", "market": "KR", "sector": "항공·유가 수혜"},
    {"id": "277810.KQ", "name": "레인보우로보틱스", "market": "KR", "sector": "코스닥·로봇"},
    {"id": "454910.KS", "name": "두산로보틱스", "market": "KR", "sector": "로봇 주도주"},
    {"id": "455850.KS", "name": "TIGER AI반도체핵심공정", "market": "KR", "sector": "반도체 ETF"},
    {"id": "445290.KS", "name": "KODEX K-로봇액티브", "market": "KR", "sector": "로봇 ETF"},
    {"id": "AVGO", "name": "브로드컴 (AVGO)", "market": "US", "sector": "AI 반도체·ASIC"},
    {"id": "MU", "name": "마이크론 (MU)", "market": "US", "sector": "AI 메모리·HBM"},
    {"id": "QCOM", "name": "퀄컴 (QCOM)", "market": "US", "sector": "온디바이스 AI"},
    {"id": "ARM", "name": "ARM (ARM)", "market": "US", "sector": "AI 칩 설계"},
    {"id": "DAL", "name": "델타항공 (DAL)", "market": "US", "sector": "항공·유가 수혜"},
    {"id": "TSLA", "name": "테슬라 (TSLA)", "market": "US", "sector": "로봇·자율주행"},
    {"id": "SOXX", "name": "SOXX (미 반도체 ETF)", "market": "US", "sector": "반도체 ETF"},
    {"id": "JETS", "name": "JETS (미 항공 ETF)", "market": "US", "sector": "항공 ETF"},
]

# 고정 관심 섹터 바구니 (기준 티커들의 1일/5일 수익률로 모멘텀 점수 및 뉴스 자동 갱신)
SECTOR_BASKETS = [
    {
        "id": "ai-semi",
        "name": "AI 반도체 & 주문형 칩(ASIC)·HBM",
        "markets": ["kr", "us"],
        "styles": ["earnings"],
        "benchTickers": ["SOXX", "AVGO", "000660.KS"],
        "newsTicker": "AVGO",
        "etfUs": ["SOXX", "SMH"],
        "etfKr": ["TIGER AI반도체핵심공정"],
        "stocksUs": ["브로드컴(AVGO)", "마이크론(MU)"],
        "stocksKr": ["SK하이닉스", "삼성전자", "가온칩스"],
        "strategy": "단기 변동성을 감안해 시초가 급등 추격보다는 장중 눌림목 구간에서 분할 매수로 접근하세요.",
        "risk": "미·중 정상회담 및 관세·수출 규제 발언에 따라 반도체 대형주 단기 변동성이 확대될 수 있습니다."
    },
    {
        "id": "npu-ondevice",
        "name": "국산 AI 반도체(NPU) & 온디바이스 AI",
        "markets": ["kr", "us"],
        "styles": ["momentum"],
        "benchTickers": ["QCOM", "ARM", "005930.KS", "399720.KQ"],
        "newsTicker": "QCOM",
        "etfUs": ["BOTZ"],
        "etfKr": ["KODEX AI반도체"],
        "stocksUs": ["퀄컴(QCOM)", "ARM"],
        "stocksKr": ["삼성전자", "가온칩스", "큐알티", "노타"],
        "strategy": "지분 투자 관련 창투사·테마주는 변동성이 크므로 실제 설계·테스트·파운드리 밸류체인 위주로 선별 대응하세요.",
        "risk": "뉴스 재료 노출 직후 급등한 소형 테마주는 차익 실현 매물이 빠르게 출회될 위험이 있습니다."
    },
    {
        "id": "airline-oil",
        "name": "항공·운송 & 유가 하락 수혜주",
        "markets": ["kr", "us"],
        "styles": ["macro"],
        "benchTickers": ["JETS", "DAL", "003490.KS"],
        "newsTicker": "JETS",
        "etfUs": ["JETS"],
        "etfKr": ["TIGER 여행레저"],
        "stocksUs": ["델타항공(DAL)", "유나이티드항공(UAL)"],
        "stocksKr": ["대한항공", "한진칼"],
        "strategy": "WTI 유가의 하향 안정화 추세와 원/달러 환율 흐름을 함께 확인하며 조정 시 분할 접근하세요.",
        "risk": "산유국 감산 논의나 지정학적 리스크로 유가가 재반등할 경우 원가 절감 수혜 폭이 축소될 수 있습니다."
    },
    {
        "id": "robot-kosdaq",
        "name": "코스닥 소부장 & 로봇 주도주",
        "markets": ["kr", "us"],
        "styles": ["momentum", "earnings"],
        "benchTickers": ["ROBO", "TSLA", "277810.KQ"],
        "newsTicker": "TSLA",
        "etfUs": ["ROBO"],
        "etfKr": ["KODEX K-로봇액티브"],
        "stocksUs": ["테슬라(TSLA)", "인튜이티브서지컬(ISRG)"],
        "stocksKr": ["레인보우로보틱스", "두산로보틱스"],
        "strategy": "개별 로봇주의 실적 변동성이 큰 만큼 로봇 액티브 ETF나 대장주 중심으로 비중을 조절하세요.",
        "risk": "미 국채 금리 상승 압력이 재부각될 경우 성장주 밸류에이션 부담이 커질 수 있습니다."
    }
]

MAX_HISTORY_POINTS = 140

def format_value(val, item):
    fmt = f"{{:,.{item['decimals']}f}}".format(val)
    if item.get("prefix"):
        return f"{item['unit']}{fmt}"
    return f"{fmt}{item['unit']}"

def get_price_and_returns(symbol):
    try:
        t = yf.Ticker(symbol)
        intra = t.history(period="1d", interval="15m")
        daily = t.history(period="7d")
        if len(daily) >= 2:
            prev_c = float(daily["Close"].iloc[-2])
            curr_c = float(intra["Close"].iloc[-1]) if len(intra) >= 1 else float(daily["Close"].iloc[-1])
            pct_1d = ((curr_c - prev_c) / prev_c) * 100
            base_5d = float(daily["Close"].iloc[0])
            pct_5d = ((curr_c - base_5d) / base_5d) * 100 if base_5d > 0 else pct_1d
            return curr_c, pct_1d, pct_5d
        elif len(daily) == 1:
            curr_c = float(intra["Close"].iloc[-1]) if len(intra) >= 1 else float(daily["Close"].iloc[-1])
            return curr_c, 0.0, 0.0
    except Exception:
        pass
    return None, 0.0, 0.0

def get_latest_news(symbol, limit=3):
    articles = []
    try:
        raw_news = yf.Ticker(symbol).news or []
        for item in raw_news[:limit]:
            # yfinance 버전에 따라 평면 구조 또는 content 중첩 구조 대응
            content = item.get("content") if isinstance(item.get("content"), dict) else item
            title = content.get("title") or item.get("title")
            provider = ""
            if isinstance(content.get("provider"), dict):
                provider = content["provider"].get("displayName", "")
            else:
                provider = item.get("publisher", "")

            link = ""
            if isinstance(content.get("canonicalUrl"), dict):
                link = content["canonicalUrl"].get("url", "")
            elif isinstance(content.get("clickThroughUrl"), dict):
                link = content["clickThroughUrl"].get("url", "")
            else:
                link = item.get("link", "")

            if title:
                articles.append({
                    "title": title,
                    "publisher": provider or "Market News",
                    "url": link
                })
    except Exception:
        pass
    return articles

def fetch_all():
    kst = timezone(timedelta(hours=9))
    now_dt = datetime.now(kst)
    now_str = now_dt.strftime("%Y.%m.%d %H:%M KST")
    short_time = now_dt.strftime("%m/%d %H:%M")

    macro_list = []
    raw_numbers = {}
    usd_krw = 1325.0

    for item in TICKERS:
        curr_close, pct_1d, _ = get_price_and_returns(item["symbol"])
        if curr_close is not None:
            raw_numbers[item["symbol"]] = round(curr_close, item["decimals"])
            if item["symbol"] == "KRW=X":
                usd_krw = curr_close
            sign = "+" if pct_1d > 0 else ""
            change_str = f"{sign}{pct_1d:.2f}%"
            change_type = "up" if pct_1d > 0 else ("down" if pct_1d < 0 else "neutral")
            val_str = format_value(curr_close, item)
        else:
            val_str = "-"
            change_str = "조회 실패"
            change_type = "neutral"

        macro_list.append({
            "label": item["label"],
            "region": item["region"],
            "value": val_str,
            "change": change_str,
            "type": change_type
        })

    quotes = []
    for w in WATCHLIST:
        price, pct_1d, _ = get_price_and_returns(w["id"])
        if price is not None:
            krw_price = round(price) if w["market"] == "KR" else round(price * usd_krw)
            quotes.append({
                "id": w["id"],
                "name": w["name"],
                "market": w["market"],
                "sector": w["sector"],
                "nativePrice": round(price, 2),
                "krwPrice": krw_price,
                "changePct": round(pct_1d, 2)
            })

    # 고정 관심 섹터 바구니별 모멘텀 점수 & 최신 뉴스 자동 산출
    updated_sectors = []
    for sec in SECTOR_BASKETS:
        perf_1d_list = []
        perf_5d_list = []
        ticker_summaries = []

        for sym in sec["benchTickers"]:
            c, p1, p5 = get_price_and_returns(sym)
            if c is not None:
                perf_1d_list.append(p1)
                perf_5d_list.append(p5)
                s_sign = "+" if p1 > 0 else ""
                ticker_summaries.append(f"{sym}({s_sign}{p1:.2f}%)")

        avg_1d = sum(perf_1d_list) / len(perf_1d_list) if perf_1d_list else 0.0
        avg_5d = sum(perf_5d_list) / len(perf_5d_list) if perf_5d_list else 0.0

        # 기본 72점 기준으로 최근 1일 수익률(가중치 3.5) + 5일 수익률(가중치 1.5) 반영하여 40~99점 산출
        raw_score = 72 + (avg_1d * 3.5) + (avg_5d * 1.5)
        score = int(max(40, min(99, round(raw_score))))

        news_items = get_latest_news(sec["newsTicker"], limit=3)
        top_headline = news_items[0]["title"] if news_items else "최신 헤드라인 수집 대기 중"

        sign_1d = "+" if avg_1d > 0 else ""
        sign_5d = "+" if avg_5d > 0 else ""
        summary_text = f"바스켓 평균 1일 {sign_1d}{avg_1d:.2f}% · 5일 {sign_5d}{avg_5d:.2f}% ({', '.join(ticker_summaries)})"
        catalyst_text = f"주요 지표 흐름: {', '.join(ticker_summaries)}. 최신 관련 이슈: {top_headline}"

        updated_sectors.append({
            "id": sec["id"],
            "name": sec["name"],
            "markets": sec["markets"],
            "styles": sec["styles"],
            "score": score,
            "avg1d": round(avg_1d, 2),
            "avg5d": round(avg_5d, 2),
            "summary": summary_text,
            "catalyst": catalyst_text,
            "news": news_items,
            "etfUs": sec["etfUs"],
            "etfKr": sec["etfKr"],
            "stocksUs": sec["stocksUs"],
            "stocksKr": sec["stocksKr"],
            "strategy": sec["strategy"],
            "risk": sec["risk"]
        })

    # 모멘텀 점수 높은 순으로 자동 정렬
    updated_sectors.sort(key=lambda x: x["score"], reverse=True)

    try:
        with open("data.json", "r", encoding="utf-8") as f:
            existing = json.load(f)
        history = existing.get("history", [])
    except FileNotFoundError:
        history = []

    snapshot_point = {
        "time": short_time,
        "kospi": raw_numbers.get("^KS11"),
        "kosdaq": raw_numbers.get("^KQ11"),
        "sp500": raw_numbers.get("^GSPC"),
        "nasdaq": raw_numbers.get("^IXIC"),
        "usdKrw": raw_numbers.get("KRW=X"),
        "wti": raw_numbers.get("CL=F")
    }

    if not history or history[-1].get("time") != short_time:
        history.append(snapshot_point)
    else:
        history[-1] = snapshot_point

    if len(history) > MAX_HISTORY_POINTS:
        history = history[-MAX_HISTORY_POINTS:]

    output = {
        "updatedAt": now_str,
        "usdKrw": round(usd_krw, 2),
        "macro": macro_list,
        "quotes": quotes,
        "history": history,
        "sectors": updated_sectors
    }

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    fetch_all()
