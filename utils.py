import requests

FMP_QUOTE_URL = "https://financialmodelingprep.com/api/v3/quote-short/{symbol}?apikey={key}"
FMP_HIST_URL = "https://financialmodelingprep.com/api/v3/historical-price-full/{symbol}?timeseries={timeseries}&apikey={key}"
PROFILE_URL = "https://financialmodelingprep.com/api/v3/profile/{symbol}?apikey={key}"

COMMON_SUFFIXES = ["", ".NS", ".BO"]

def resolve_symbol(symbol: str, api_key: str):
    if not symbol or not api_key:
        return symbol
    symbol = symbol.strip().upper()
    tried = []
    for suf in COMMON_SUFFIXES:
        candidate = symbol if (suf == "" and "." in symbol) else symbol + suf
        if candidate in tried:
            continue
        tried.append(candidate)
        try:
            url = FMP_QUOTE_URL.format(symbol=candidate, key=api_key)
            r = requests.get(url, timeout=6)
            if r.status_code == 200:
                data = r.json()
                if isinstance(data, list) and len(data) > 0 and 'price' in data[0]:
                    return candidate
        except Exception:
            pass
    return symbol

def fetch_current_price(symbol: str, api_key: str):
    resolved = resolve_symbol(symbol, api_key)
    if not api_key:
        return None
    try:
        url = FMP_QUOTE_URL.format(symbol=resolved, key=api_key)
        r = requests.get(url, timeout=6)
        r.raise_for_status()
        data = r.json()
        if isinstance(data, list) and len(data) > 0 and 'price' in data[0]:
            return {"price": data[0]['price'], "timestamp": data[0].get('timestamp')}
        return None
    except Exception:
        return None

def fetch_history(symbol: str, api_key: str, timeseries: int = 800):
    resolved = resolve_symbol(symbol, api_key)
    if not api_key:
        return None
    try:
        url = FMP_HIST_URL.format(symbol=resolved, timeseries=timeseries, key=api_key)
        r = requests.get(url, timeout=20)
        r.raise_for_status()
        data = r.json()
        return data.get('historical')
    except Exception:
        return None

def fetch_profile(symbol: str, api_key: str):
    if not api_key:
        return {}
    try:
        url = PROFILE_URL.format(symbol=symbol, key=api_key)
        r = requests.get(url, timeout=8)
        r.raise_for_status()
        data = r.json()
        if isinstance(data, list) and len(data) > 0:
            return data[0]
        return {}
    except Exception:
        return {}
