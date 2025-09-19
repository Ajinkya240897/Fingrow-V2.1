# predictor.py with reload capability
import os, joblib, math, json, threading
from datetime import datetime
from .utils import fetch_current_price, fetch_history, fetch_profile
import numpy as np

MODEL_DIR = os.path.join(os.path.dirname(__file__), "model")
XGB_PATH = os.path.join(MODEL_DIR, "model_xgb.joblib")
LGB_PATH = os.path.join(MODEL_DIR, "model_lgb.joblib")
STATS_PATH = os.path.join(MODEL_DIR, "model_stats.json")

_lock = threading.Lock()
_MODELS = {}
_MODEL_STATS = {}
_MODEL_MTIMES = {}

def _load_models_internal():
    models = {}
    mtimes = {}
    try:
        if os.path.exists(XGB_PATH):
            models['xgb'] = joblib.load(XGB_PATH)
            mtimes['xgb'] = os.path.getmtime(XGB_PATH)
        if os.path.exists(LGB_PATH):
            models['lgb'] = joblib.load(LGB_PATH)
            mtimes['lgb'] = os.path.getmtime(LGB_PATH)
    except Exception as e:
        models['load_error'] = str(e)
    stats = {}
    if os.path.exists(STATS_PATH):
        try:
            with open(STATS_PATH, 'r') as fh:
                stats = json.load(fh)
        except Exception:
            stats = {}
    return models, stats, mtimes

def reload_models_if_needed():
    global _MODELS, _MODEL_STATS, _MODEL_MTIMES
    with _lock:
        models, stats, mtimes = _load_models_internal()
        if mtimes != _MODEL_MTIMES:
            _MODELS = models
            _MODEL_STATS = stats
            _MODEL_MTIMES = mtimes
            print(f"[predictor] Models reloaded at {datetime.now().isoformat()}, keys: {list(_MODELS.keys())}")

reload_models_if_needed()

HORIZON_DAYS = {'3-15_days': 10, '1-3_months': 45, '3-6_months': 120, '1-3_years': 540}

def _build_features_from_history(history):
    if not history or len(history) < 6:
        return None
    closes = [h['close'] for h in reversed(history)]
    window = closes[-30:]
    close = window[-1]
    ret1 = (window[-1] - window[-2]) / window[-2] if len(window) >= 2 and window[-2] != 0 else 0.0
    ret5 = (window[-1] - window[-6]) / window[-6] if len(window) >= 6 and window[-6] != 0 else 0.0
    mean30 = sum(window)/len(window)
    std30 = (sum((x-mean30)**2 for x in window)/len(window))**0.5
    return [close, ret1, ret5, mean30, std30]

def _fundamentals_score_from_profile(profile):
    score = 50
    try:
        pe = float(profile.get('priceEarningsRatio') or 0) or 0
        mcap = float(profile.get('mktCap') or 0) or 0
        if pe and pe < 15:
            score += 10
        if mcap and mcap > 1e10:
            score += 10
    except Exception:
        pass
    return int(max(1, min(100, score)))

def predict_stock(ticker: str, horizon: str, fmp_key: str = None):
    reload_models_if_needed()
    cur = fetch_current_price(ticker, fmp_key)
    history = fetch_history(ticker, fmp_key)
    profile = fetch_profile(ticker, fmp_key) if fmp_key else {}
    if cur is None or history is None:
        raise RuntimeError('Live data required for model predictions. Provide a valid FMP API key.')
    current_price = float(cur['price'])
    features = _build_features_from_history(history)
    if not features:
        raise RuntimeError('Not enough history to build features.')
    if not _MODELS:
        raise RuntimeError('Model artifacts not found. Train models locally or include model files in model directory.')
    X = np.array(features).reshape(1, -1)
    preds = []
    if 'xgb' in _MODELS:
        try: preds.append(float(_MODELS['xgb'].predict(X)[0]))
        except Exception: pass
    if 'lgb' in _MODELS:
        try: preds.append(float(_MODELS['lgb'].predict(X)[0]))
        except Exception: pass
    if not preds:
        raise RuntimeError('Model prediction failed.')
    pred_return = float(sum(preds)/len(preds))
    days = HORIZON_DAYS.get(horizon, 45)
    scale = (days / 30.0) ** 0.5
    scaled_return = pred_return * scale
    predicted_price = current_price * (1 + scaled_return)
    resid_std = _MODEL_STATS.get('resid_std', None)
    spread = max(0.02, abs(scaled_return)*0.6 + (resid_std or 0)*math.sqrt(days/30.0))
    p05 = predicted_price * (1 - spread)
    p25 = predicted_price * (1 - spread/2)
    p50 = predicted_price
    p75 = predicted_price * (1 + spread/2)
    p95 = predicted_price * (1 + spread)
    implied_return_percent = (predicted_price - current_price) / current_price * 100.0
    fund_score = _fundamentals_score_from_profile(profile)
    momentum = 'Positive' if features[1] > 0.005 else ('Negative' if features[1] < -0.005 else 'Neutral')
    sigma_q = (p75 - p25)/2
    buy_threshold = predicted_price - 0.8 * sigma_q
    sell_target = predicted_price + 0.5 * sigma_q
    stop_loss = current_price * 0.88
    if current_price <= buy_threshold and implied_return_percent >= 6:
        decision = 'Buy below'
    elif implied_return_percent >= 3 and fund_score >= 40:
        decision = 'Hold'
    else:
        decision = 'Sell'
    plain = (f"Model predicts ~{predicted_price:.2f} for horizon {horizon}. Expected return {implied_return_percent:.1f}%. Momentum is {momentum}. Fundamentals score {fund_score}/100.")
    return {
        "ticker": ticker,
        "resolved_symbol": ticker + ".NS",
        "current_price": round(current_price, 2),
        "predicted_price": round(predicted_price, 2),
        "predicted_return_percent": round(implied_return_percent, 2),
        "confidence_score": max(20, min(95, int(80 - abs(scaled_return)*200))),
        "quantiles": {"p05": round(p05,2), "p25": round(p25,2), "p50": round(p50,2), "p75": round(p75,2), "p95": round(p95,2)},
        "momentum": {"value": None, "label": momentum},
        "fundamentals_score": int(max(1, min(100, fund_score))),
        "recommendation": {
            "decision": decision,
            "buy_below": round(buy_threshold,2),
            "sell_target": round(sell_target,2),
            "hold_until": round(sell_target,2),
            "stop_loss": round(stop_loss,2),
            "short_reason": f"{decision} at {round(buy_threshold,2)} or follow hold/sell guidance.",
            "plain_language_reason": plain
        },
        "top_factors": [
            {"name": "Model signal", "why": "Recent returns and patterns"},
            {"name": "Momentum", "why": f"Momentum = {momentum}"}
        ],
        "model": {"name": "ensemble-30d-return", "version": _MODEL_STATS.get('version','1.0')}
    }
