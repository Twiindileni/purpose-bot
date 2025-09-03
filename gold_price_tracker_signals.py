#!/usr/bin/env python3
"""
GOLD Price Tracker with Trading Signals - Real-time GOLD price data with market analysis
Author: Your Name
Description: This script fetches real-time GOLD price data and provides trading signals
             based on technical analysis indicators
"""

import time
import datetime
import requests
import json
import sys
import statistics

class GoldPriceAnalyzer:
    def __init__(self):
        """Initialize the Gold Price Analyzer with price history"""
        self.price_history = []
        self.max_history = 50  # Keep last 50 price points for analysis
        self.signals = []
        self.last_signal_time = None
        self.signal_cooldown = 300  # 5 minutes between signals
        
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
            'lower': lower_band
        }
    
    def analyze_market(self, current_price):
        """Analyze market and generate trading signals"""
        signals = []
        current_time = datetime.datetime.now()
        
        # Check cooldown period
        if (self.last_signal_time and 
            (current_time - self.last_signal_time).seconds < self.signal_cooldown):
            return signals
        
        # Calculate indicators
        sma_20 = self.calculate_sma(20)
        sma_10 = self.calculate_sma(10)
        rsi = self.calculate_rsi(14)
        bb = self.calculate_bollinger_bands(20, 2)
        
        # Generate signals based on indicators
        if sma_10 and sma_20:
            # Moving Average Crossover
            if sma_10 > sma_20 and len(self.price_history) >= 2:
                prev_sma_10 = self.calculate_sma(10)
                if prev_sma_10 and prev_sma_10 <= sma_20:
                    signals.append({
                        'type': 'BUY',
                        'reason': 'Golden Cross (SMA 10 crossed above SMA 20)',
                        'strength': 'STRONG',
                        'price': current_price,
                        'timestamp': current_time
                    })
            
            elif sma_10 < sma_20 and len(self.price_history) >= 2:
                prev_sma_10 = self.calculate_sma(10)
                if prev_sma_10 and prev_sma_10 >= sma_20:
                    signals.append({
                        'type': 'SELL',
                        'reason': 'Death Cross (SMA 10 crossed below SMA 20)',
                        'strength': 'STRONG',
                        'price': current_price,
                        'timestamp': current_time
                    })
        
        # RSI Signals
        if rsi:
            if rsi < 30:
                signals.append({
                    'type': 'BUY',
                    'reason': f'RSI oversold ({rsi:.1f})',
                    'strength': 'MEDIUM',
                    'price': current_price,
                    'timestamp': current_time
                })
            elif rsi > 70:
                signals.append({
                    'type': 'SELL',
                    'reason': f'RSI overbought ({rsi:.1f})',
                    'strength': 'MEDIUM',
                    'price': current_price,
                    'timestamp': current_time
                })
        
        # Bollinger Bands Signals
        if bb:
            if current_price <= bb['lower']:
                signals.append({
                    'type': 'BUY',
                    'reason': f'Price at lower Bollinger Band (${bb["lower"]:.2f})',
                    'strength': 'MEDIUM',
                    'price': current_price,
                    'timestamp': current_time
                })
            elif current_price >= bb['upper']:
                signals.append({
                    'type': 'SELL',
                    'reason': f'Price at upper Bollinger Band (${bb["upper"]:.2f})',
                    'strength': 'MEDIUM',
                    'price': current_price,
                    'timestamp': current_time
                })
        
        # Price momentum
        if len(self.price_history) >= 5:
            recent_prices = [p['price'] for p in self.price_history[-5:]]
            price_change = ((recent_prices[-1] - recent_prices[0]) / recent_prices[0]) * 100
            
            if price_change > 2:  # 2% increase in last 5 minutes
                signals.append({
                    'type': 'BUY',
                    'reason': f'Strong upward momentum (+{price_change:.1f}% in 5min)',
                    'strength': 'WEAK',
                    'price': current_price,
                    'timestamp': current_time
                })
            elif price_change < -2:  # 2% decrease in last 5 minutes
                signals.append({
                    'type': 'SELL',
                    'reason': f'Strong downward momentum ({price_change:.1f}% in 5min)',
                    'strength': 'WEAK',
                    'price': current_price,
                    'timestamp': current_time
                })
        
        # Update last signal time if signals generated
        if signals:
            self.last_signal_time = current_time
            self.signals.extend(signals)
        
        return signals
    
    def print_price_with_analysis(self, price_data):
        """Print price data with technical analysis"""
        if not price_data:
            return
        
        timestamp = price_data['timestamp'].strftime("%Y-%m-%d %H:%M:%S")
        current_price = price_data['price']
        
        print(f"\n[{timestamp}] GOLD: ${current_price:.2f}")
        print(f"    Open: {price_data['open']} | High: {price_data['high']} | Low: {price_data['low']}")
        print(f"    Volume: {price_data['volume']}")
        print(f"    Source: {price_data['source']}")
        
        # Calculate and display indicators
        sma_20 = self.calculate_sma(20)
        sma_10 = self.calculate_sma(10)
        rsi = self.calculate_rsi(14)
        bb = self.calculate_bollinger_bands(20, 2)
        
        print("\n📊 Technical Indicators:")
        if sma_20:
            print(f"    SMA 20: ${sma_20:.2f}")
        if sma_10:
            print(f"    SMA 10: ${sma_10:.2f}")
        if rsi:
            rsi_status = "🔴 Overbought" if rsi > 70 else "🟢 Oversold" if rsi < 30 else "🟡 Neutral"
            print(f"    RSI 14: {rsi:.1f} {rsi_status}")
        if bb:
            print(f"    BB Upper: ${bb['upper']:.2f}")
            print(f"    BB Middle: ${bb['middle']:.2f}")
            print(f"    BB Lower: ${bb['lower']:.2f}")
        
        # Analyze market and generate signals
        signals = self.analyze_market(current_price)
        
        if signals:
            print(f"\n🚨 TRADING SIGNALS ({len(signals)} new):")
            for signal in signals:
                signal_time = signal['timestamp'].strftime("%H:%M:%S")
                signal_icon = "🟢" if signal['type'] == 'BUY' else "🔴"
                strength_icon = "🔥" if signal['strength'] == 'STRONG' else "⚡" if signal['strength'] == 'MEDIUM' else "💡"
                
                print(f"    {signal_icon} {signal['type']} {strength_icon} [{signal_time}]")
                print(f"        {signal['reason']}")
                print(f"        Price: ${signal['price']:.2f}")
        else:
            print("\n📈 No new signals at this time")
        
        print("-" * 80)
    
    def show_recent_signals(self, count=10):
        """Show recent trading signals"""
        if not self.signals:
            print("No signals generated yet")
            return
        
        print(f"\n📋 Recent Trading Signals (Last {min(count, len(self.signals))}):")
        print("-" * 60)
        
        for signal in self.signals[-count:]:
            signal_time = signal['timestamp'].strftime("%Y-%m-%d %H:%M:%S")
            signal_icon = "🟢" if signal['type'] == 'BUY' else "🔴"
            strength_icon = "🔥" if signal['strength'] == 'STRONG' else "⚡" if signal['strength'] == 'MEDIUM' else "💡"
            
            print(f"{signal_icon} {signal['type']} {strength_icon} [{signal_time}]")
            print(f"    {signal['reason']}")
            print(f"    Price: ${signal['price']:.2f}")
            print()
    
    def continuous_tracking_with_signals(self, interval_seconds=30):
        """Continuously track GOLD price with trading signals"""
        print(f"Starting GOLD price tracking with trading signals... (Updates every {interval_seconds} seconds)")
        print("Press Ctrl+C to stop")
        print("=" * 80)
        
        try:
            while True:
                price_data = self.get_gold_price()
                
                if price_data:
                    self.print_price_with_analysis(price_data)
                else:
                    print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Failed to fetch price data")
                
                time.sleep(interval_seconds)
                
        except KeyboardInterrupt:
            print("\nPrice tracking stopped by user.")
            self.show_recent_signals()
            sys.exit(0)

def main():
    """Main function with enhanced menu system"""
    analyzer = GoldPriceAnalyzer()
    
    print("GOLD Price Tracker with Trading Signals - Real-time Market Analysis")
    print("=" * 70)
    
    while True:
        print("\nChoose an option:")
        print("1. Single price check with analysis")
        print("2. Continuous tracking with signals (30-second intervals)")
        print("3. Continuous tracking with signals (custom interval)")
        print("4. Show recent trading signals")
        print("5. Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == '1':
            print("Fetching current GOLD price and analyzing market...")
            price_data = analyzer.get_gold_price()
            if price_data:
                analyzer.print_price_with_analysis(price_data)
            else:
                print("Failed to fetch price data")
        elif choice == '2':
            analyzer.continuous_tracking_with_signals(30)
        elif choice == '3':
            try:
                interval = int(input("Enter interval in seconds (e.g., 60): "))
                if interval < 5:
                    print("Interval must be at least 5 seconds to avoid rate limiting")
                    continue
                analyzer.continuous_tracking_with_signals(interval)
            except ValueError:
                print("Please enter a valid number")
        elif choice == '4':
            analyzer.show_recent_signals()
        elif choice == '5':
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main() 