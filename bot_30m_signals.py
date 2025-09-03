#!/usr/bin/env python3
"""
30-Min GOLD Signal Bot (PURPOSE BOT) - writes signals to Supabase
- Aggregates 1m data to 30m bars
- Computes RSI, MACD, Stochastic, Bollinger, EMA/SMA
- Generates BUY/SELL/NEUTRAL signals and persists to Supabase
"""

import os
import time
import datetime as dt
import statistics
import requests
from typing import List, Dict, Optional
from dotenv import load_dotenv
from supabase import create_client, Client

# -------------------- Config --------------------
load_dotenv(dotenv_path=".env")
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY")
SYMBOL = "GC=F"  # Gold futures symbol from Yahoo Finance
INTERVAL_SECONDS = 60  # fetch every minute; aggregate into 30m

# -------------------- Supabase --------------------
SUPABASE: Optional[Client] = None
if SUPABASE_URL and SUPABASE_SERVICE_KEY:
	SUPABASE = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)

# -------------------- Data Fetch --------------------

def fetch_yahoo_1m(symbol: str) -> Optional[Dict]:
	try:
		url = "https://query1.finance.yahoo.com/v8/finance/chart/" + symbol
		params = {"interval": "1m", "range": "1d"}
		headers = {"User-Agent": "Mozilla/5.0"}
		r = requests.get(url, params=params, headers=headers, timeout=10)
		r.raise_for_status()
		return r.json()
	except Exception as e:
		print(f"Yahoo fetch error: {e}")
		return None

# -------------------- Aggregation --------------------

def aggregate_to_30m(chart_json: Dict) -> List[Dict]:
	"""Convert Yahoo 1m chart JSON to list of 30m bars with ohlc and close price."""
	result = chart_json.get("chart", {}).get("result", [])
	if not result:
		return []
	data = result[0]
	timestamps = data.get("timestamp", [])
	indicators = data.get("indicators", {})
	quotes = indicators.get("quote", [{}])[0]
	opens = quotes.get("open", [])
	highs = quotes.get("high", [])
	lows = quotes.get("low", [])
	closes = quotes.get("close", [])

	bars = []
	bucket = []
	for i, ts in enumerate(timestamps):
		if i >= len(closes) or closes[i] is None:
			continue
		bucket.append({
			"ts": ts,
			"open": opens[i] if i < len(opens) else closes[i],
			"high": highs[i] if i < len(highs) else closes[i],
			"low": lows[i] if i < len(lows) else closes[i],
			"close": closes[i]
		})
		# 30 samples ~ 30 minutes
		if len(bucket) == 30:
			bar = {
				"start_ts": bucket[0]["ts"],
				"end_ts": bucket[-1]["ts"],
				"open": bucket[0]["open"],
				"high": max(b["high"] for b in bucket),
				"low": min(b["low"] for b in bucket),
				"close": bucket[-1]["close"],
			}
			bars.append(bar)
			bucket = []
	return bars

# -------------------- Indicators --------------------

def sma(values: List[float], period: int) -> Optional[float]:
	if len(values) < period:
		return None
	return statistics.mean(values[-period:])

def ema(values: List[float], period: int) -> Optional[float]:
	if len(values) < period:
		return None
	mult = 2 / (period + 1)
	value = values[0]
	for v in values[1:]:
		value = v * mult + value * (1 - mult)
	return value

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

def macd(values: List[float], fast: int = 12, slow: int = 26, signal: int = 9) -> Dict:
	ema_fast = ema(values, fast)
	ema_slow = ema(values, slow)
	if ema_fast is None or ema_slow is None:
		return {"macd": None, "signal": None, "hist": None}
	macd_line = ema_fast - ema_slow
	# approximate signal as SMA of last few macd deltas if not enough history
	return {"macd": macd_line, "signal": None, "hist": None}

def stochastic(highs: List[float], lows: List[float], closes: List[float], k_period: int = 14, d_period: int = 3) -> Optional[Dict]:
	if len(closes) < k_period:
		return None
	range_high = max(highs[-k_period:])
	range_low = min(lows[-k_period:])
	if range_high == range_low:
		k = 50.0
	else:
		k = (closes[-1] - range_low) / (range_high - range_low) * 100
	# simple D as SMA of last d k values (approx)
	d = k
	return {"k": k, "d": d}

def bollinger(values: List[float], period: int = 20, std_dev: int = 2) -> Optional[Dict]:
	if len(values) < period:
		return None
	mid = statistics.mean(values[-period:])
	std = statistics.stdev(values[-period:])
	return {"upper": mid + std_dev * std, "mid": mid, "lower": mid - std_dev * std}

# -------------------- Signal Logic --------------------

def generate_signal(bars: List[Dict]) -> Optional[Dict]:
	if len(bars) < 30:  # need enough 30m bars for stability
		return None
	closes = [b["close"] for b in bars]
	highs = [b["high"] for b in bars]
	lows = [b["low"] for b in bars]

	sma10 = sma(closes, 10)
	sma20 = sma(closes, 20)
	rsi14 = rsi(closes, 14)
	bb = bollinger(closes, 20, 2)
	stoch = stochastic(highs, lows, closes, 14, 3)
	m = macd(closes, 12, 26, 9)

	reasons = []
	side = "NEUTRAL"

	if sma10 and sma20:
		if sma10 > sma20:
			reasons.append("Trend up (SMA10>SMA20)")
			if rsi14 and rsi14 < 60:
				side = "BUY"
		elif sma10 < sma20:
			reasons.append("Trend down (SMA10<SMA20)")
			if rsi14 and rsi14 > 40:
				side = "SELL"

	if bb:
		pos = (closes[-1] - bb["lower"]) / (bb["upper"] - bb["lower"]) * 100
		if pos < 20:
			reasons.append("Near lower BB")
			if side != "SELL":
				side = "BUY"
		elif pos > 80:
			reasons.append("Near upper BB")
			if side != "BUY":
				side = "SELL"

	if stoch:
		if stoch["k"] < 20:
			reasons.append("Stoch oversold")
			if side != "SELL":
				side = "BUY"
		elif stoch["k"] > 80:
			reasons.append("Stoch overbought")
			if side != "BUY":
				side = "SELL"

	if side == "NEUTRAL":
		reasons.append("No strong confluence")

	return {
		"symbol": SYMBOL,
		"timeframe": "30m",
		"side": side,
		"price": closes[-1],
		"reasons": ", ".join(reasons),
		"generated_at": dt.datetime.utcnow().isoformat() + "Z"
	}

# -------------------- Supabase Write --------------------

def upsert_signal(signal: Dict) -> None:
	if SUPABASE is None:
		print("Supabase not configured; skipping DB write.")
		return
	try:
		SUPABASE.table("signals").insert(signal).execute()
		print("Saved signal to Supabase.")
	except Exception as e:
		print(f"Supabase write error: {e}")

# -------------------- Main Loop --------------------

def main():
	print("PURPOSE BOT - 30m Signal Generator")
	print("Collecting 1m data and aggregating to 30m...")
	while True:
		chart = fetch_yahoo_1m(SYMBOL)
		if not chart:
			time.sleep(INTERVAL_SECONDS)
			continue
		bars_30m = aggregate_to_30m(chart)
		signal = generate_signal(bars_30m)
		if signal:
			print(f"[{signal['generated_at']}] {signal['timeframe']} {signal['side']} @ {signal['price']:.2f} | {signal['reasons']}")
			upsert_signal(signal)
		else:
			print(f"[{dt.datetime.utcnow().isoformat()}Z] Not enough data yet for 30m signal")
		time.sleep(INTERVAL_SECONDS)

if __name__ == "__main__":
	main()