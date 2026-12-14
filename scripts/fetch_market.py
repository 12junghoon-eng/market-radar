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

def format_value(val, item):
    fmt = f"{{:,.{item['decimals']}f}}".format(val)
    if item.get("prefix"):
        return f"{item['unit']}{fmt}"
    return f"{fmt}{item['unit']}"

def fetch_all():
    kst = timezone(timedelta(hours=9))
    now_str = datetime.now(kst).strftime("%Y.%m.%d %H:%M KST")
    macro_list = []

    for item in TICKERS:
        try:
            ticker = yf.Ticker(item["symbol"])
            hist = ticker.history(period="5d")
            if len(hist) >= 2:
                prev_close = float(hist["Close"].iloc[-2])
                curr_close = float(hist["Close"].iloc[-1])
                pct = ((curr_close - prev_close) / prev_close) * 100
                sign = "+" if pct > 0 else ""
                change_str = f"{sign}{pct:.2f}%"
                change_type = "up" if pct > 0 else ("down" if pct < 0 else "neutral")
                val_str = format_value(curr_close, item)
            elif len(hist) == 1:
                curr_close = float(hist["Close"].iloc[-1])
                val_str = format_value(curr_close, item)
                change_str = "보합"
                change_type = "neutral"
            else:
                val_str = "-"
                change_str = "데이터 없음"
                change_type = "neutral"
        except Exception:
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

    # 기존 data.json이 있으면 섹터 정보는 유지하고 매크로/갱신시각만 업데이트
    try:
        with open("data.json", "r", encoding="utf-8") as f:
            existing = json.load(f)
        sectors = existing.get("sectors", [])
    except FileNotFoundError:
        sectors = []

    output = {
        "updatedAt": now_str,
        "macro": macro_list,
        "sectors": sectors
    }

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    fetch_all()
