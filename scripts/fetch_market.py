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

MAX_HISTORY_POINTS = 140  # 약 1주일치 1시간 단위 데이터 유지

def format_value(val, item):
    fmt = f"{{:,.{item['decimals']}f}}".format(val)
    if item.get("prefix"):
        return f"{item['unit']}{fmt}"
    return f"{fmt}{item['unit']}"

def get_price_info(symbol):
    try:
        # 장중 최신 가격 반영을 위해 1일 15분봉 우선 조회 후 없으면 일봉 fallback
        t = yf.Ticker(symbol)
        intra = t.history(period="1d", interval="15m")
        daily = t.history(period="5d")
        if len(daily) >= 2:
            prev_c = float(daily["Close"].iloc[-2])
            curr_c = float(intra["Close"].iloc[-1]) if len(intra) >= 1 else float(daily["Close"].iloc[-1])
            pct = ((curr_c - prev_c) / prev_c) * 100
            return curr_c, pct
        elif len(daily) == 1:
            curr_c = float(intra["Close"].iloc[-1]) if len(intra) >= 1 else float(daily["Close"].iloc[-1])
            return curr_c, 0.0
    except Exception:
        pass
    return None, 0.0

def fetch_all():
    kst = timezone(timedelta(hours=9))
    now_dt = datetime.now(kst)
    now_str = now_dt.strftime("%Y.%m.%d %H:%M KST")
    short_time = now_dt.strftime("%m/%d %H:%M")

    macro_list = []
    raw_numbers = {}
    usd_krw = 1325.0

    for item in TICKERS:
        curr_close, pct = get_price_info(item["symbol"])
        if curr_close is not None:
            raw_numbers[item["symbol"]] = round(curr_close, item["decimals"])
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
        history = existing.get("history", [])
    except FileNotFoundError:
        sectors = []
        history = []

    # 시간대별 스냅샷 포인트 추가
    snapshot_point = {
        "time": short_time,
        "kospi": raw_numbers.get("^KS11"),
        "kosdaq": raw_numbers.get("^KQ11"),
        "sp500": raw_numbers.get("^GSPC"),
        "nasdaq": raw_numbers.get("^IXIC"),
        "usdKrw": raw_numbers.get("KRW=X"),
        "wti": raw_numbers.get("CL=F")
    }

    # 같은 시각(분 단위 동일) 중복 방지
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
        "sectors": sectors
    }

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    fetch_all()
