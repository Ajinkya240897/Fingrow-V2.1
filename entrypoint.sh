#!/bin/sh
set -e
echo "Fingrow Pro V2.0 entrypoint: checking models and starting retrainer + server."
MODEL_DIR="/app/app/model"
if [ ! -f "$MODEL_DIR/model_xgb.joblib" ] || [ ! -f "$MODEL_DIR/model_lgb.joblib" ]; then
  if [ -n "$FMP_API_KEY" ]; then
    echo "Model artifacts missing. Running initial training (may take time depending on tickers)..."
    python /app/train/train_with_fmp_full.py --key "$FMP_API_KEY" --tickers ${TRAIN_TICKERS:-"TCS.NS INFY.NS RELIANCE.NS"} --timeseries ${TRAIN_TIMESERIES:-800} --lookback ${TRAIN_LOOKBACK:-30} --forward ${TRAIN_FORWARD:-30} || echo 'Initial training failed or timed out.'
  else
    echo "No FMP_API_KEY; skipping initial training."
  fi
fi
if [ -n "$FMP_API_KEY" ]; then
  echo "Starting background retrainer..."
  nohup python /app/app/retrainer.py > /app/retrainer.log 2>&1 &
else
  echo "FMP_API_KEY not set; retrainer not started."
fi
echo "Starting Uvicorn server..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
