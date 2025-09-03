#!/usr/bin/env python3
"""
Alternative GOLD Price Tracker - Real-time XAUUSD price data from TradingView
Author: Your Name
Description: This script fetches real-time GOLD (XAUUSD) price data from TradingView
             using multiple exchange combinations for better reliability
"""

import time
import datetime
from tradingview_ta import TA_Handler, Interval
import sys

def get_gold_price():
    """
    Fetch real-time GOLD (XAUUSD) price data from TradingView
    Returns: Dictionary containing price information or None if error
    """
    # Try different exchange and symbol combinations
    combinations = [
        {"symbol": "XAUUSD", "exchange": "FOREXCOM", "screener": "forex"},
        {"symbol": "XAUUSD", "exchange": "OANDA", "screener": "forex"},
        {"symbol": "GOLD", "exchange": "FOREXCOM", "screener": "forex"},
        {"symbol": "XAUUSD", "exchange": "FX_IDC", "screener": "forex"},
        {"symbol": "GOLD", "exchange": "FX_IDC", "screener": "forex"},
        {"symbol": "XAUUSD", "exchange": "FXCM", "screener": "forex"},
        {"symbol": "GOLD", "exchange": "FXCM", "screener": "forex"},
    ]
    
    for combo in combinations:
        try:
            print(f"Trying {combo['symbol']} on {combo['exchange']}...")
            
            handler = TA_Handler(
                symbol=combo['symbol'],
                exchange=combo['exchange'],
                screener=combo['screener'],
                interval=Interval.INTERVAL_1_MINUTE,
                timeout=10
            )
            
            # Get the analysis data
            analysis = handler.get_analysis()
            
            # Extract the current price from the analysis
            current_price = analysis.indicators['close']
            
            # Get additional useful information
            price_data = {
                'price': current_price,
                'open': analysis.indicators.get('open', 'N/A'),
                'high': analysis.indicators.get('high', 'N/A'),
                'low': analysis.indicators.get('low', 'N/A'),
                'volume': analysis.indicators.get('volume', 'N/A'),
                'recommendation': analysis.summary['RECOMMENDATION'],
                'timestamp': datetime.datetime.now(),
                'source': f"{combo['symbol']} on {combo['exchange']}"
            }
            
            print(f"✅ Success! Using {combo['symbol']} on {combo['exchange']}")
            return price_data
            
        except Exception as e:
            print(f"❌ Failed: {e}")
            continue
    
    print("❌ All exchange combinations failed")
    return None

def print_price_with_timestamp(price_data):
    """
    Print the price data with a formatted timestamp
    """
    if price_data:
        timestamp = price_data['timestamp'].strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] GOLD (XAUUSD): ${price_data['price']:.2f}")
        print(f"    Open: ${price_data['open']:.2f} | High: ${price_data['high']:.2f} | Low: ${price_data['low']:.2f}")
        print(f"    Recommendation: {price_data['recommendation']}")
        print(f"    Source: {price_data['source']}")
        print("-" * 60)

def continuous_price_tracking(interval_seconds=30):
    """
    Continuously track GOLD price at specified intervals
    Args:
        interval_seconds: Time between price checks (default: 30 seconds)
    """
    print(f"Starting GOLD price tracking... (Updates every {interval_seconds} seconds)")
    print("Press Ctrl+C to stop")
    print("=" * 60)
    
    try:
        while True:
            # Get current price data
            price_data = get_gold_price()
            
            if price_data:
                # Print the price with timestamp
                print_price_with_timestamp(price_data)
            else:
                print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Failed to fetch price data")
            
            # Wait for the specified interval
            time.sleep(interval_seconds)
            
    except KeyboardInterrupt:
        print("\nPrice tracking stopped by user.")
        sys.exit(0)

def single_price_check():
    """
    Get a single price check
    """
    print("Fetching current GOLD price...")
    price_data = get_gold_price()
    
    if price_data:
        print_price_with_timestamp(price_data)
    else:
        print("Failed to fetch price data")

def main():
    """
    Main function - handles user input and starts the appropriate mode
    """
    print("Alternative GOLD Price Tracker - Real-time XAUUSD Data")
    print("=" * 50)
    
    while True:
        print("\nChoose an option:")
        print("1. Single price check")
        print("2. Continuous tracking (30-second intervals)")
        print("3. Continuous tracking (custom interval)")
        print("4. Exit")
        
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == '1':
            single_price_check()
        elif choice == '2':
            continuous_price_tracking(30)
        elif choice == '3':
            try:
                interval = int(input("Enter interval in seconds (e.g., 60): "))
                if interval < 5:
                    print("Interval must be at least 5 seconds to avoid rate limiting")
                    continue
                continuous_price_tracking(interval)
            except ValueError:
                print("Please enter a valid number")
        elif choice == '4':
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main() 