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

# 모의투자 가능한 추천 종목 & ETF 리스트
WATCHLIST = [
    # 한국 종목 / ETF
    {"id": "000660.KS", "name": "SK하이닉스", "market": "KR", "sector": "AI 반도체·HBM"},
    {"id": "005930.KS", "name": "삼성전자", "market": "KR", "sector": "AI 반도체·NPU"},
    {"id": "399720.KQ", "name": "가온칩스", "market": "KR", "sector": "AI 반도체·ASIC"},
    {"id": "346010.KQ", "name": "큐알티", "market": "KR", "sector": "국산 AI 반도체"},
    {"id": "003490.KS", "name": "대한항공", "market": "KR", "sector": "항공·유가 수혜"},
    {"id": "277810.KQ", "name": "레인보우로보틱스", "market": "KR", "sector": "코스닥·로봇"},
    {"id": "454910.KS", "name": "두산로보틱스", "market": "KR", "sector": "로봇 주도주"},
    {"id": "455850.KS", "name": "TIGER AI반도체핵심공정", "market": "KR", "sector": "반도체 ETF"},
    {"id": "445290.KS", "name": "KODEX K-로봇액티브", "market": "KR", "sector": "로봇 ETF"},
    # 미국 종목 / ETF
    {"id": "AVGO", "name": "브로드컴 (AVGO)", "market": "US", "sector": "AI 반도체·ASIC"},
    {"id": "MU", "name": "마이크론 (MU)", "market": "US", "sector": "AI 메모리·HBM"},
    {"id": "QCOM", "name": "퀄컴 (QCOM)", "market": "US", "sector": "온디바이스 AI"},
    {"id": "ARM", "name": "ARM (ARM)", "market": "US", "sector": "AI 칩 설계"},
    {"id": "DAL", "name": "델타항공 (DAL)", "market": "US", "sector": "항공·유가 수혜"},
    {"id": "TSLA", "name": "테슬라 (TSLA)", "market": "US", "sector": "로봇·자율주행"},
    {"id": "SOXX", "name": "SOXX (미 반도체 ETF)", "market": "US", "sector": "반도체 ETF"},
    {"id": "JETS", "name": "JETS (미 항공 ETF)", "market": "US", "sector": "항공 ETF"},
]

def format_value(val, item):
    fmt = f"{{:,.{item['decimals']}f}}".format(val)
    if item.get("prefix"):
        return f"{item['unit']}{fmt}"
    return f"{fmt}{item['unit']}"

def get_price_info(symbol):
    try:
        hist = yf.Ticker(symbol).history(period="5d")
        if len(hist) >= 2:
            prev_c = float(hist["Close"].iloc[-2])
            curr_c = float(hist["Close"].iloc[-1])
            pct = ((curr_c - prev_c) / prev_c) * 100
            return curr_c, pct
        elif len(hist) == 1:
            return float(hist["Close"].iloc[-1]), 0.0
    except Exception:
        pass
    return None, 0.0

def fetch_all():
    kst = timezone(timedelta(hours=9))
    now_str = datetime.now(kst).strftime("%Y.%m.%d %H:%M KST")
    macro_list = []
    usd_krw = 1325.0

    for item in TICKERS:
        curr_close, pct = get_price_info(item["symbol"])
        if curr_close is not None:
            if item["symbol"] == "KRW=X":
                usd_krw = curr_close
            sign = "+" if pct > 0 else ""
            change_str = f"{sign}{pct:.2f}%"
            change_type = "up" if pct > 0 else ("down" if pct < 0 else "neutral")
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

    # 추천 종목/ETF 현재가 수집 (원화 환산가 포함)
    quotes = []
    for w in WATCHLIST:
        price, pct = get_price_info(w["id"])
        if price is not None:
            krw_price = round(price) if w["market"] == "KR" else round(price * usd_krw)
            quotes.append({
                "id": w["id"],
                "name": w["name"],
                "market": w["market"],
                "sector": w["sector"],
                "nativePrice": round(price, 2),
                "krwPrice": krw_price,
                "changePct": round(pct, 2)
            })

    try:
        with open("data.json", "r", encoding="utf-8") as f:
            existing = json.load(f)
        sectors = existing.get("sectors", [])
    except FileNotFoundError:
        sectors = []

    output = {
        "updatedAt": now_str,
        "usdKrw": round(usd_krw, 2),
        "macro": macro_list,
        "quotes": quotes,
        "sectors": sectors
    }

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    fetch_all()
