#!/usr/bin/env python3
import os, time, subprocess, shlex, sys, traceback
TRAIN_INTERVAL = int(os.environ.get('RETRAIN_INTERVAL_SECONDS', '86400'))
FMP_KEY = os.environ.get('FMP_API_KEY')
TRAIN_TICKERS = os.environ.get('TRAIN_TICKERS', 'TCS.NS INFY.NS RELIANCE.NS HDFC.NS ICICIBANK.NS')
TRAIN_SCRIPT = '/app/train/train_with_fmp_full.py'
def run_training_once():
    if not FMP_KEY:
        print('[retrainer] No FMP_API_KEY set; skipping remote training.')
        return False
    cmd = f"{sys.executable} {TRAIN_SCRIPT} --key {shlex.quote(FMP_KEY)} --tickers {TRAIN_TICKERS} --timeseries {os.environ.get('TRAIN_TIMESERIES','800')} --lookback {os.environ.get('TRAIN_LOOKBACK','30')} --forward {os.environ.get('TRAIN_FORWARD','30')}"
    print('[retrainer] Running:', cmd)
    try:
        subprocess.check_call(cmd, shell=True, cwd='/app', stdout=sys.stdout, stderr=sys.stderr)
        print('[retrainer] Training completed successfully.')
        return True
    except Exception as e:
        print('[retrainer] Training failed:', e)
        traceback.print_exc()
        return False
def main_loop():
    run_training_once()
    while True:
        time.sleep(TRAIN_INTERVAL)
        run_training_once()
if __name__ == '__main__':
    main_loop()
