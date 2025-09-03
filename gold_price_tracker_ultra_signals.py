#!/usr/bin/env python3
"""
Ultra-Sensitive GOLD Price Tracker with Maximum Trading Signals - Real-time market analysis
Author: Your Name
Description: This script fetches real-time GOLD price data and provides ultra-sensitive trading signals
             with Williams %R, ATR, and enhanced technical analysis for maximum signal generation
"""

import time
import datetime
import requests
import json
import sys
import statistics
import math

class UltraGoldAnalyzer:
    def __init__(self):
        """Initialize the Ultra Gold Price Analyzer with maximum sensitivity"""
        self.price_history = []
        self.max_history = 100  # Keep more data points for better analysis
        self.signals = []
        self.last_signal_time = None
        self.signal_cooldown = 30  # Ultra-fast: 30 seconds between signals
        self.ultra_sensitivity = True  # Enable ultra sensitivity mode
        
    def get_gold_price_yahoo(self):
        """
        Fetch GOLD price using Yahoo Finance API
        Returns: Dictionary containing price information or None if error
        """
        try:
            # Yahoo Finance API endpoint for GOLD
            url = "https://query1.finance.yahoo.com/v8/finance/chart/GC=F"
            params = {
                "interval": "1m",
                "range": "1d"
            }
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, params=params, headers=headers, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if "chart" in data and "result" in data["chart"] and data["chart"]["result"]:
                result = data["chart"]["result"][0]
                meta = result.get("meta", {})
                current_price = meta.get("regularMarketPrice", 0)
                
                if current_price > 0:
                    price_data = {
                        'price': current_price,
                        'open': meta.get("regularMarketOpen", "N/A"),
                        'high': meta.get("regularMarketDayHigh", "N/A"),
                        'low': meta.get("regularMarketDayLow", "N/A"),
                        'volume': meta.get("regularMarketVolume", "N/A"),
                        'timestamp': datetime.datetime.now(),
                        'source': 'Yahoo Finance API'
                    }
                    
                    return price_data
                else:
                    raise Exception("No valid price data found")
            else:
                raise Exception("No chart data found")
                
        except Exception as e:
            print(f"Yahoo Finance API error: {e}")
            return None
    
    def get_gold_price(self):
        """Get current GOLD price and add to history"""
        price_data = self.get_gold_price_yahoo()
        
        if price_data:
            # Add to price history
            self.price_history.append(price_data)
            if len(self.price_history) > self.max_history:
                self.price_history.pop(0)
            
            return price_data
        return None
    
    def calculate_sma(self, period=20):
        """Calculate Simple Moving Average"""
        if len(self.price_history) < period:
            return None
        
        prices = [p['price'] for p in self.price_history[-period:]]
        return statistics.mean(prices)
    
    def calculate_ema(self, period=12):
        """Calculate Exponential Moving Average"""
        if len(self.price_history) < period:
            return None
        
        prices = [p['price'] for p in self.price_history]
        multiplier = 2 / (period + 1)
        
        ema = prices[0]
        for price in prices[1:]:
            ema = (price * multiplier) + (ema * (1 - multiplier))
        
        return ema
    
    def calculate_rsi(self, period=14):
        """Calculate Relative Strength Index"""
        if len(self.price_history) < period + 1:
            return None
        
        prices = [p['price'] for p in self.price_history[-period-1:]]
        gains = []
        losses = []
        
        for i in range(1, len(prices)):
            change = prices[i] - prices[i-1]
            if change > 0:
                gains.append(change)
                losses.append(0)
            else:
                gains.append(0)
                losses.append(abs(change))
        
        if len(gains) < period:
            return None
        
        avg_gain = statistics.mean(gains[-period:])
        avg_loss = statistics.mean(losses[-period:])
        
        if avg_loss == 0:
            return 100
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def calculate_williams_r(self, period=14):
        """Calculate Williams %R"""
        if len(self.price_history) < period:
            return None
        
        prices = [p['price'] for p in self.price_history[-period:]]
        highs = [p['high'] if p['high'] != 'N/A' else p['price'] for p in self.price_history[-period:]]
        lows = [p['low'] if p['low'] != 'N/A' else p['price'] for p in self.price_history[-period:]]
        
        current_price = prices[-1]
        highest_high = max(highs)
        lowest_low = min(lows)
        
        if highest_high == lowest_low:
            williams_r = -50
        else:
            williams_r = ((highest_high - current_price) / (highest_high - lowest_low)) * -100
        
        return williams_r
    
    def calculate_atr(self, period=14):
        """Calculate Average True Range"""
        if len(self.price_history) < period + 1:
            return None
        
        true_ranges = []
        
        for i in range(1, len(self.price_history)):
            current_high = self.price_history[i]['high'] if self.price_history[i]['high'] != 'N/A' else self.price_history[i]['price']
            current_low = self.price_history[i]['low'] if self.price_history[i]['low'] != 'N/A' else self.price_history[i]['price']
            prev_close = self.price_history[i-1]['price']
            
            tr1 = current_high - current_low
            tr2 = abs(current_high - prev_close)
            tr3 = abs(current_low - prev_close)
            
            true_range = max(tr1, tr2, tr3)
            true_ranges.append(true_range)
        
        if len(true_ranges) < period:
            return None
        
        atr = statistics.mean(true_ranges[-period:])
        return atr
    
    def calculate_macd(self, fast=12, slow=26, signal=9):
        """Calculate MACD (Moving Average Convergence Divergence)"""
        if len(self.price_history) < slow:
            return None
        
        ema_fast = self.calculate_ema(fast)
        ema_slow = self.calculate_ema(slow)
        
        if ema_fast is None or ema_slow is None:
            return None
        
        macd_line = ema_fast - ema_slow
        
        # Calculate signal line (EMA of MACD)
        if len(self.price_history) >= slow + signal:
            macd_values = []
            for i in range(signal):
                if len(self.price_history) >= slow - i:
                    ema_f = self.calculate_ema(fast)
                    ema_s = self.calculate_ema(slow)
                    if ema_f and ema_s:
                        macd_values.append(ema_f - ema_s)
            
            if macd_values:
                signal_line = statistics.mean(macd_values)
                histogram = macd_line - signal_line
                
                return {
                    'macd': macd_line,
                    'signal': signal_line,
                    'histogram': histogram
                }
        
        return {'macd': macd_line, 'signal': None, 'histogram': None}
    
    def calculate_stochastic(self, k_period=14, d_period=3):
        """Calculate Stochastic Oscillator"""
        if len(self.price_history) < k_period:
            return None
        
        prices = [p['price'] for p in self.price_history[-k_period:]]
        highs = [p['high'] if p['high'] != 'N/A' else p['price'] for p in self.price_history[-k_period:]]
        lows = [p['low'] if p['low'] != 'N/A' else p['price'] for p in self.price_history[-k_period:]]
        
        current_price = prices[-1]
        highest_high = max(highs)
        lowest_low = min(lows)
        
        if highest_high == lowest_low:
            k_percent = 50
        else:
            k_percent = ((current_price - lowest_low) / (highest_high - lowest_low)) * 100
        
        # Calculate %D (SMA of %K)
        if len(self.price_history) >= k_period + d_period:
            k_values = []
            for i in range(d_period):
                if len(self.price_history) >= k_period - i:
                    p = [p['price'] for p in self.price_history[-(k_period-i):]]
                    h = [p['high'] if p['high'] != 'N/A' else p['price'] for p in self.price_history[-(k_period-i):]]
                    l = [p['low'] if p['low'] != 'N/A' else p['price'] for p in self.price_history[-(k_period-i):]]
                    
                    cp = p[-1]
                    hh = max(h)
                    ll = min(l)
                    
                    if hh == ll:
                        k_val = 50
                    else:
                        k_val = ((cp - ll) / (hh - ll)) * 100
                    k_values.append(k_val)
            
            d_percent = statistics.mean(k_values)
        else:
            d_percent = k_percent
        
        return {
            'k_percent': k_percent,
            'd_percent': d_percent
        }
    
    def calculate_bollinger_bands(self, period=20, std_dev=2):
        """Calculate Bollinger Bands"""
        if len(self.price_history) < period:
            return None
        
        prices = [p['price'] for p in self.price_history[-period:]]
        sma = statistics.mean(prices)
        std = statistics.stdev(prices)
        
        upper_band = sma + (std_dev * std)
        lower_band = sma - (std_dev * std)
        
        return {
            'upper': upper_band,
            'middle': sma,
            'lower': lower_band,
            'width': (upper_band - lower_band) / sma * 100  # Bandwidth percentage
        }
    
    def analyze_market_ultra(self, current_price):
        """Ultra-sensitive market analysis with maximum signal generation"""
        signals = []
        current_time = datetime.datetime.now()
        
        # Check cooldown period (ultra-fast)
        if (self.last_signal_time and 
            (current_time - self.last_signal_time).seconds < self.signal_cooldown):
            return signals
        
        # Calculate all indicators
        sma_20 = self.calculate_sma(20)
        sma_10 = self.calculate_sma(10)
        sma_5 = self.calculate_sma(5)
        sma_3 = self.calculate_sma(3)
        rsi = self.calculate_rsi(14)
        williams_r = self.calculate_williams_r(14)
        atr = self.calculate_atr(14)
        macd = self.calculate_macd(12, 26, 9)
        stoch = self.calculate_stochastic(14, 3)
        bb = self.calculate_bollinger_bands(20, 2)
        
        # ULTRA-SENSITIVE SIGNAL GENERATION
        
        # 1. RSI Signals (Ultra-sensitive: 40/60 instead of 30/70)
        if rsi:
            if rsi < 40:  # Ultra-sensitive oversold
                signals.append({
                    'type': 'BUY',
                    'reason': f'RSI ultra-oversold ({rsi:.1f} < 40)',
                    'strength': 'STRONG',
                    'price': current_price,
                    'timestamp': current_time,
                    'indicator': 'RSI'
                })
            elif rsi > 60:  # Ultra-sensitive overbought
                signals.append({
                    'type': 'SELL',
                    'reason': f'RSI ultra-overbought ({rsi:.1f} > 60)',
                    'strength': 'STRONG',
                    'price': current_price,
                    'timestamp': current_time,
                    'indicator': 'RSI'
                })
        
        # 2. Williams %R Signals
        if williams_r:
            if williams_r < -80:  # Oversold
                signals.append({
                    'type': 'BUY',
                    'reason': f'Williams %R oversold ({williams_r:.1f} < -80)',
                    'strength': 'MEDIUM',
                    'price': current_price,
                    'timestamp': current_time,
                    'indicator': 'Williams %R'
                })
            elif williams_r > -20:  # Overbought
                signals.append({
                    'type': 'SELL',
                    'reason': f'Williams %R overbought ({williams_r:.1f} > -20)',
                    'strength': 'MEDIUM',
                    'price': current_price,
                    'timestamp': current_time,
                    'indicator': 'Williams %R'
                })
        
        # 3. ATR Volatility Signals
        if atr and len(self.price_history) >= 5:
            recent_atr = self.calculate_atr(5)  # Recent ATR
            if recent_atr and atr:
                volatility_ratio = recent_atr / atr
                if volatility_ratio > 1.5:  # High volatility
                    signals.append({
                        'type': 'BUY',
                        'reason': f'High volatility detected (ATR ratio: {volatility_ratio:.2f})',
                        'strength': 'WEAK',
                        'price': current_price,
                        'timestamp': current_time,
                        'indicator': 'ATR'
                    })
        
        # 4. Moving Average Signals (Ultra-sensitive)
        if sma_3 and sma_5 and sma_10:
            # Ultra-short-term momentum
            if sma_3 > sma_5 and current_price > sma_3:
                signals.append({
                    'type': 'BUY',
                    'reason': 'Ultra-short momentum (SMA 3 > SMA 5)',
                    'strength': 'MEDIUM',
                    'price': current_price,
                    'timestamp': current_time,
                    'indicator': 'SMA'
                })
            elif sma_3 < sma_5 and current_price < sma_3:
                signals.append({
                    'type': 'SELL',
                    'reason': 'Ultra-short weakness (SMA 3 < SMA 5)',
                    'strength': 'MEDIUM',
                    'price': current_price,
                    'timestamp': current_time,
                    'indicator': 'SMA'
                })
        
        # 5. MACD Signals (More sensitive)
        if macd and macd['signal']:
            if macd['macd'] > macd['signal'] and macd['histogram'] > 0:
                signals.append({
                    'type': 'BUY',
                    'reason': f'MACD bullish (MACD: {macd["macd"]:.2f} > Signal: {macd["signal"]:.2f})',
                    'strength': 'MEDIUM',
                    'price': current_price,
                    'timestamp': current_time,
                    'indicator': 'MACD'
                })
            elif macd['macd'] < macd['signal'] and macd['histogram'] < 0:
                signals.append({
                    'type': 'SELL',
                    'reason': f'MACD bearish (MACD: {macd["macd"]:.2f} < Signal: {macd["signal"]:.2f})',
                    'strength': 'MEDIUM',
                    'price': current_price,
                    'timestamp': current_time,
                    'indicator': 'MACD'
                })
        
        # 6. Stochastic Signals (More sensitive)
        if stoch:
            if stoch['k_percent'] < 25 and stoch['d_percent'] < 25:  # More sensitive
                signals.append({
                    'type': 'BUY',
                    'reason': f'Stochastic oversold (K: {stoch["k_percent"]:.1f}%, D: {stoch["d_percent"]:.1f}%)',
                    'strength': 'MEDIUM',
                    'price': current_price,
                    'timestamp': current_time,
                    'indicator': 'Stochastic'
                })
            elif stoch['k_percent'] > 75 and stoch['d_percent'] > 75:  # More sensitive
                signals.append({
                    'type': 'SELL',
                    'reason': f'Stochastic overbought (K: {stoch["k_percent"]:.1f}%, D: {stoch["d_percent"]:.1f}%)',
                    'strength': 'MEDIUM',
                    'price': current_price,
                    'timestamp': current_time,
                    'indicator': 'Stochastic'
                })
        
        # 7. Bollinger Bands Signals (Ultra-sensitive)
        if bb:
            bb_position = (current_price - bb['lower']) / (bb['upper'] - bb['lower']) * 100
            
            if bb_position < 15:  # Ultra-sensitive lower band
                signals.append({
                    'type': 'BUY',
                    'reason': f'Near lower Bollinger Band ({bb_position:.1f}% from bottom)',
                    'strength': 'MEDIUM',
                    'price': current_price,
                    'timestamp': current_time,
                    'indicator': 'Bollinger Bands'
                })
            elif bb_position > 85:  # Ultra-sensitive upper band
                signals.append({
                    'type': 'SELL',
                    'reason': f'Near upper Bollinger Band ({bb_position:.1f}% from top)',
                    'strength': 'MEDIUM',
                    'price': current_price,
                    'timestamp': current_time,
                    'indicator': 'Bollinger Bands'
                })
        
        # 8. Price Momentum (Ultra-sensitive: 0.5% instead of 1%)
        if len(self.price_history) >= 2:
            recent_prices = [p['price'] for p in self.price_history[-2:]]
            price_change = ((recent_prices[-1] - recent_prices[0]) / recent_prices[0]) * 100
            
            if price_change > 0.5:  # Ultra-sensitive upward
                signals.append({
                    'type': 'BUY',
                    'reason': f'Strong upward momentum (+{price_change:.1f}% in 2min)',
                    'strength': 'WEAK',
                    'price': current_price,
                    'timestamp': current_time,
                    'indicator': 'Momentum'
                })
            elif price_change < -0.5:  # Ultra-sensitive downward
                signals.append({
                    'type': 'SELL',
                    'reason': f'Strong downward momentum ({price_change:.1f}% in 2min)',
                    'strength': 'WEAK',
                    'price': current_price,
                    'timestamp': current_time,
                    'indicator': 'Momentum'
                })
        
        # 9. Volume-based signals (if volume data available)
        if len(self.price_history) >= 3:
            recent_volumes = [p['volume'] for p in self.price_history[-3:] if p['volume'] != 'N/A']
            if len(recent_volumes) >= 2:
                avg_volume = statistics.mean(recent_volumes)
                current_volume = recent_volumes[-1]
                if current_volume > avg_volume * 1.5:  # 50% above average
                    signals.append({
                        'type': 'BUY',
                        'reason': f'High volume spike ({current_volume} vs avg {avg_volume:.0f})',
                        'strength': 'WEAK',
                        'price': current_price,
                        'timestamp': current_time,
                        'indicator': 'Volume'
                    })
        
        # Update last signal time if signals generated
        if signals:
            self.last_signal_time = current_time
            self.signals.extend(signals)
        
        return signals
    
    def print_ultra_analysis(self, price_data):
        """Print ultra-detailed technical analysis"""
        if not price_data:
            return
        
        timestamp = price_data['timestamp'].strftime("%Y-%m-%d %H:%M:%S")
        current_price = price_data['price']
        
        print(f"\n{'='*100}")
        print(f"🚀 ULTRA-SENSITIVE ANALYSIS - [{timestamp}] GOLD: ${current_price:.2f}")
        print(f"{'='*100}")
        
        # Basic price info
        print(f"📊 PRICE DATA:")
        print(f"    Current: ${current_price:.2f}")
        print(f"    Open: {price_data['open']} | High: {price_data['high']} | Low: {price_data['low']}")
        print(f"    Volume: {price_data['volume']}")
        print(f"    Source: {price_data['source']}")
        
        # Calculate all indicators
        sma_20 = self.calculate_sma(20)
        sma_10 = self.calculate_sma(10)
        sma_5 = self.calculate_sma(5)
        sma_3 = self.calculate_sma(3)
        rsi = self.calculate_rsi(14)
        williams_r = self.calculate_williams_r(14)
        atr = self.calculate_atr(14)
        macd = self.calculate_macd(12, 26, 9)
        stoch = self.calculate_stochastic(14, 3)
        bb = self.calculate_bollinger_bands(20, 2)
        
        # Moving Averages
        print(f"\n📈 MOVING AVERAGES:")
        if sma_3:
            sma3_status = "🟢 Above" if current_price > sma_3 else "🔴 Below"
            print(f"    SMA 3: ${sma_3:.2f} {sma3_status}")
        if sma_5:
            sma5_status = "🟢 Above" if current_price > sma_5 else "🔴 Below"
            print(f"    SMA 5: ${sma_5:.2f} {sma5_status}")
        if sma_10:
            sma10_status = "🟢 Above" if current_price > sma_10 else "🔴 Below"
            print(f"    SMA 10: ${sma_10:.2f} {sma10_status}")
        if sma_20:
            sma20_status = "🟢 Above" if current_price > sma_20 else "🔴 Below"
            print(f"    SMA 20: ${sma_20:.2f} {sma20_status}")
        
        # RSI
        print(f"\n🔄 RSI (14):")
        if rsi:
            if rsi < 40:
                rsi_status = "🟢 Ultra-Oversold"
            elif rsi > 60:
                rsi_status = "🔴 Ultra-Overbought"
            elif rsi < 50:
                rsi_status = "🟡 Bearish"
            else:
                rsi_status = "🟡 Bullish"
            print(f"    Value: {rsi:.1f} {rsi_status}")
        else:
            print(f"    Insufficient data")
        
        # Williams %R
        print(f"\n📉 Williams %R (14):")
        if williams_r:
            if williams_r < -80:
                wr_status = "🟢 Oversold"
            elif williams_r > -20:
                wr_status = "🔴 Overbought"
            elif williams_r < -50:
                wr_status = "🟡 Bearish"
            else:
                wr_status = "🟡 Bullish"
            print(f"    Value: {williams_r:.1f} {wr_status}")
        else:
            print(f"    Insufficient data")
        
        # ATR
        print(f"\n📏 ATR (14):")
        if atr:
            print(f"    Value: {atr:.2f}")
            if len(self.price_history) >= 5:
                recent_atr = self.calculate_atr(5)
                if recent_atr:
                    volatility_ratio = recent_atr / atr
                    if volatility_ratio > 1.2:
                        print(f"    Volatility: HIGH (Ratio: {volatility_ratio:.2f})")
                    elif volatility_ratio < 0.8:
                        print(f"    Volatility: LOW (Ratio: {volatility_ratio:.2f})")
                    else:
                        print(f"    Volatility: NORMAL (Ratio: {volatility_ratio:.2f})")
        else:
            print(f"    Insufficient data")
        
        # MACD
        print(f"\n📊 MACD:")
        if macd:
            print(f"    MACD Line: {macd['macd']:.2f}")
            if macd['signal']:
                macd_status = "🟢 Bullish" if macd['macd'] > macd['signal'] else "🔴 Bearish"
                print(f"    Signal Line: {macd['signal']:.2f} {macd_status}")
                print(f"    Histogram: {macd['histogram']:.2f}")
            else:
                print(f"    Signal Line: Calculating...")
        else:
            print(f"    Insufficient data")
        
        # Stochastic
        print(f"\n📉 Stochastic Oscillator:")
        if stoch:
            k_status = "🟢 Oversold" if stoch['k_percent'] < 25 else "🔴 Overbought" if stoch['k_percent'] > 75 else "🟡 Neutral"
            d_status = "🟢 Oversold" if stoch['d_percent'] < 25 else "🔴 Overbought" if stoch['d_percent'] > 75 else "🟡 Neutral"
            print(f"    %K: {stoch['k_percent']:.1f}% {k_status}")
            print(f"    %D: {stoch['d_percent']:.1f}% {d_status}")
        else:
            print(f"    Insufficient data")
        
        # Bollinger Bands
        print(f"\n📏 Bollinger Bands:")
        if bb:
            bb_position = (current_price - bb['lower']) / (bb['upper'] - bb['lower']) * 100
            bb_status = "🟢 Near Lower" if bb_position < 20 else "🔴 Near Upper" if bb_position > 80 else "🟡 Middle"
            print(f"    Upper: ${bb['upper']:.2f}")
            print(f"    Middle: ${bb['middle']:.2f}")
            print(f"    Lower: ${bb['lower']:.2f}")
            print(f"    Position: {bb_position:.1f}% from bottom {bb_status}")
            print(f"    Bandwidth: {bb['width']:.1f}%")
        else:
            print(f"    Insufficient data")
        
        # Market sentiment summary
        print(f"\n🎯 ULTRA-SENSITIVE MARKET SENTIMENT:")
        bullish_count = 0
        bearish_count = 0
        
        if sma_3 and current_price > sma_3: bullish_count += 1
        if sma_5 and current_price > sma_5: bullish_count += 1
        if sma_10 and current_price > sma_10: bullish_count += 1
        if sma_20 and current_price > sma_20: bullish_count += 1
        if rsi and rsi > 50: bullish_count += 1
        if williams_r and williams_r > -50: bullish_count += 1
        if macd and macd['macd'] > macd.get('signal', 0): bullish_count += 1
        if stoch and stoch['k_percent'] > 50: bullish_count += 1
        if bb and bb_position > 50: bullish_count += 1
        
        bearish_count = 9 - bullish_count
        
        if bullish_count > bearish_count:
            sentiment = "🟢 BULLISH"
        elif bearish_count > bullish_count:
            sentiment = "🔴 BEARISH"
        else:
            sentiment = "🟡 NEUTRAL"
        
        print(f"    Overall: {sentiment} ({bullish_count} bullish vs {bearish_count} bearish indicators)")
        
        # Analyze market and generate signals
        signals = self.analyze_market_ultra(current_price)
        
        if signals:
            print(f"\n🚨 ULTRA-SENSITIVE TRADING SIGNALS ({len(signals)} new):")
            for signal in signals:
                signal_time = signal['timestamp'].strftime("%H:%M:%S")
                signal_icon = "🟢" if signal['type'] == 'BUY' else "🔴"
                strength_icon = "🔥" if signal['strength'] == 'STRONG' else "⚡" if signal['strength'] == 'MEDIUM' else "💡"
                
                print(f"    {signal_icon} {signal['type']} {strength_icon} [{signal_time}] - {signal['indicator']}")
                print(f"        {signal['reason']}")
                print(f"        Price: ${signal['price']:.2f}")
        else:
            print(f"\n📈 No new signals at this time")
        
        print(f"{'='*100}")
    
    def show_recent_signals(self, count=15):
        """Show recent trading signals"""
        if not self.signals:
            print("No signals generated yet")
            return
        
        print(f"\n📋 Recent Ultra-Sensitive Trading Signals (Last {min(count, len(self.signals))}):")
        print("-" * 100)
        
        for signal in self.signals[-count:]:
            signal_time = signal['timestamp'].strftime("%Y-%m-%d %H:%M:%S")
            signal_icon = "🟢" if signal['type'] == 'BUY' else "🔴"
            strength_icon = "🔥" if signal['strength'] == 'STRONG' else "⚡" if signal['strength'] == 'MEDIUM' else "💡"
            
            print(f"{signal_icon} {signal['type']} {strength_icon} [{signal_time}] - {signal['indicator']}")
            print(f"    {signal['reason']}")
            print(f"    Price: ${signal['price']:.2f}")
            print()
    
    def continuous_ultra_tracking(self, interval_seconds=30):
        """Ultra-sensitive continuous tracking"""
        print(f"🚀 Starting ULTRA-SENSITIVE GOLD price tracking...")
        print(f"Updates every {interval_seconds} seconds | Ultra Sensitivity: ON")
        print(f"Signal cooldown: {self.signal_cooldown} seconds")
        print("Press Ctrl+C to stop")
        print("=" * 100)
        
        try:
            while True:
                price_data = self.get_gold_price()
                
                if price_data:
                    self.print_ultra_analysis(price_data)
                else:
                    print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Failed to fetch price data")
                
                time.sleep(interval_seconds)
                
        except KeyboardInterrupt:
            print("\nPrice tracking stopped by user.")
            self.show_recent_signals()
            sys.exit(0)

def main():
    """Main function with ultra-enhanced menu system"""
    analyzer = UltraGoldAnalyzer()
    
    print("🚀 Ultra-Sensitive GOLD Price Tracker with Maximum Trading Signals")
    print("=" * 80)
    
    while True:
        print("\nChoose an option:")
        print("1. Single price check with ultra analysis")
        print("2. Continuous ultra tracking (30-second intervals)")
        print("3. Continuous ultra tracking (custom interval)")
        print("4. Show recent ultra signals")
        print("5. Toggle ultra sensitivity mode")
        print("6. Exit")
        
        choice = input("\nEnter your choice (1-6): ").strip()
        
        if choice == '1':
            print("Fetching current GOLD price and performing ultra analysis...")
            price_data = analyzer.get_gold_price()
            if price_data:
                analyzer.print_ultra_analysis(price_data)
            else:
                print("Failed to fetch price data")
        elif choice == '2':
            analyzer.continuous_ultra_tracking(30)
        elif choice == '3':
            try:
                interval = int(input("Enter interval in seconds (e.g., 60): "))
                if interval < 5:
                    print("Interval must be at least 5 seconds to avoid rate limiting")
                    continue
                analyzer.continuous_ultra_tracking(interval)
            except ValueError:
                print("Please enter a valid number")
        elif choice == '4':
            analyzer.show_recent_signals()
        elif choice == '5':
            analyzer.ultra_sensitivity = not analyzer.ultra_sensitivity
            print(f"Ultra sensitivity mode: {'ON' if analyzer.ultra_sensitivity else 'OFF'}")
        elif choice == '6':
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main() 