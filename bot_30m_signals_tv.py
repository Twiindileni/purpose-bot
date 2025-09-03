#!/usr/bin/env python3
"""
PURPOSE BOT - 30m Signals using TradingView (tvdatafeed)
- Fetches 30m candles for XAUUSD from FOREXCOM
- Computes indicators and writes signals to Supabase
"""

import os
import datetime as dt
import statistics
from typing import List, Dict, Optional
from dotenv import load_dotenv
from supabase import create_client
import pandas as pd

from tvdatafeed import TvDatafeed, Interval

load_dotenv(dotenv_path='.env')
SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_SERVICE_KEY = os.getenv('SUPABASE_SERVICE_KEY') or os.getenv('SUPABASE_ANON_KEY')
TV_USERNAME = os.getenv('TRADINGVIEW_USERNAME')
TV_PASSWORD = os.getenv('TRADINGVIEW_PASSWORD')

supabase = None
if SUPABASE_URL and SUPABASE_SERVICE_KEY:
	supabase = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)

# -------------------- Indicators --------------------

def sma(values: List[float], period: int) -> Optional[float]:
	if len(values) < period:
		return None
	return statistics.mean(values[-period:])

def rsi(values: List[float], period: int = 14) -> Optional[float]:
	if len(values) < period + 1:
		return None
	gains, losses = [], []
	for i in range(1, period + 1):
		delta = values[-period - 1 + i] - values[-period - 1 + i - 1]
		if delta > 0:
			gains.append(delta)
			losses.append(0)
		else:
			gains.append(0)
			losses.append(-delta)
	avg_gain = statistics.mean(gains)
	avg_loss = statistics.mean(losses)
	if avg_loss == 0:
		return 100.0
	rs = avg_gain / avg_loss
	return 100 - (100 / (1 + rs))

def bollinger(values: List[float], period: int = 20, std_dev: int = 2) -> Optional[Dict]:
	if len(values) < period:
		return None
	mid = statistics.mean(values[-period:])
	std = statistics.stdev(values[-period:])
	return {"upper": mid + std_dev * std, "mid": mid, "lower": mid - std_dev * std}

# -------------------- Signal Logic --------------------

def generate_signal(closes: List[float], highs: List[float], lows: List[float]) -> Dict:
	sma10 = sma(closes, 10)
	sma20 = sma(closes, 20)
	rsi14 = rsi(closes, 14)
	bb = bollinger(closes, 20, 2)

	side = 'NEUTRAL'
	reasons = []

	if sma10 and sma20:
		if sma10 > sma20:
			reasons.append('Trend up (SMA10>SMA20)')
			if rsi14 and rsi14 < 60:
				side = 'BUY'
		elif sma10 < sma20:
			reasons.append('Trend down (SMA10<SMA20)')
			if rsi14 and rsi14 > 40:
				side = 'SELL'

	if bb:
		pos = (closes[-1] - bb['lower']) / (bb['upper'] - bb['lower']) * 100
		if pos < 20:
			reasons.append('Near lower BB')
			if side != 'SELL':
				side = 'BUY'
		elif pos > 80:
			reasons.append('Near upper BB')
			if side != 'BUY':
				side = 'SELL'

	return {
		"side": side,
		"reasons": ", ".join(reasons) if reasons else "No strong confluence"
	}

# -------------------- Main --------------------

def main():
	if not TV_USERNAME or not TV_PASSWORD:
		print('Set TRADINGVIEW_USERNAME and TRADINGVIEW_PASSWORD in .env')
		return
	print('Connecting to TradingView...')
	tv = TvDatafeed(TV_USERNAME, TV_PASSWORD)
	print('Fetching 30m candles for FOREXCOM:XAUUSD...')
	df: pd.DataFrame = tv.get_hist(symbol='XAUUSD', exchange='FOREXCOM', interval=Interval.in_30_minute, n_bars=500)
	if df is None or df.empty:
		print('No data returned from TradingView')
		return
	# Ensure ascending by time
	df = df.sort_index()
	closes = df['close'].tolist()
	highs = df['high'].tolist()
	lows = df['low'].tolist()
	last_close = closes[-1]

	s = generate_signal(closes, highs, lows)
	record = {
		"symbol": "XAUUSD",
		"timeframe": "30m",
		"side": s['side'],
		"price": float(last_close),
		"reasons": s['reasons'],
		"generated_at": dt.datetime.utcnow().isoformat() + 'Z',
	}
	print(f"[TV] 30m {record['side']} @ {record['price']:.2f} | {record['reasons']}")
	if supabase:
		try:
			supabase.table('signals').insert(record).execute()
			print('Saved signal to Supabase.')
		except Exception as e:
			print(f'Supabase write error: {e}')

if __name__ == '__main__':
	main()