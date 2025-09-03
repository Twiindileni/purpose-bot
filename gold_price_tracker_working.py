#!/usr/bin/env python3
"""
Working GOLD Price Tracker - Real-time GOLD price data using reliable free APIs
Author: Your Name
Description: This script fetches real-time GOLD price data using free financial APIs
"""

import time
import datetime
import requests
import json
import sys

def get_gold_price_metals_api():
    """
    Fetch GOLD price using Metals-API (free tier with API key)
    Returns: Dictionary containing price information or None if error
    """
    try:
        # Metals-API endpoint for GOLD
        url = "https://api.metals.live/v1/spot/gold"
        
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        if data and len(data) > 0:
            # Get the latest price
            current_price = data[0]['price']
            
            price_data = {
                'price': current_price,
                'open': 'N/A',
                'high': 'N/A',
                'low': 'N/A',
                'volume': 'N/A',
                'recommendation': 'N/A',
                'timestamp': datetime.datetime.now(),
                'source': 'Metals-API'
            }
            
            return price_data
        else:
            raise Exception("No price data found")
            
    except Exception as e:
        print(f"Metals-API error: {e}")
        return None

def get_gold_price_finnhub():
    """
    Fetch GOLD price using Finnhub API (free tier with API key)
    Returns: Dictionary containing price information or None if error
    """
    try:
        # Finnhub API endpoint for GOLD futures
        url = "https://finnhub.io/api/v1/quote"
        params = {
            "symbol": "GC=F",  # Gold futures symbol
            "token": "demo"    # Using demo token for testing
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        if "c" in data and data["c"] > 0:  # Current price
            current_price = data["c"]
            
            price_data = {
                'price': current_price,
                'open': data.get("o", "N/A"),
                'high': data.get("h", "N/A"),
                'low': data.get("l", "N/A"),
                'volume': data.get("v", "N/A"),
                'recommendation': 'N/A',
                'timestamp': datetime.datetime.now(),
                'source': 'Finnhub API'
            }
            
            return price_data
        else:
            raise Exception("No price data found")
            
    except Exception as e:
        print(f"Finnhub API error: {e}")
        return None

def get_gold_price_yahoo():
    """
    Fetch GOLD price using Yahoo Finance API (free, no API key needed)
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
                    'recommendation': 'N/A',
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

def get_gold_price():
    """
    Fetch real-time GOLD price data using multiple free APIs
    Returns: Dictionary containing price information or None if error
    """
    # Try multiple APIs in order of preference
    apis = [
        ("Yahoo Finance API", get_gold_price_yahoo),
        ("Metals-API", get_gold_price_metals_api),
        ("Finnhub API", get_gold_price_finnhub)
    ]
    
    for api_name, api_function in apis:
        try:
            print(f"Trying {api_name}...")
            price_data = api_function()
            if price_data:
                print(f"✅ Success! Using {api_name}")
                return price_data
        except Exception as e:
            print(f"❌ {api_name} failed: {e}")
            continue
    
    print("❌ All APIs failed")
    return None

def print_price_with_timestamp(price_data):
    """
    Print the price data with a formatted timestamp
    """
    if price_data:
        timestamp = price_data['timestamp'].strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] GOLD: ${price_data['price']:.2f}")
        
        # Handle different data types for OHLC values
        open_price = price_data['open'] if price_data['open'] != 'N/A' else 'N/A'
        high_price = price_data['high'] if price_data['high'] != 'N/A' else 'N/A'
        low_price = price_data['low'] if price_data['low'] != 'N/A' else 'N/A'
        
        if open_price != 'N/A' and high_price != 'N/A' and low_price != 'N/A':
            print(f"    Open: ${open_price:.2f} | High: ${high_price:.2f} | Low: ${low_price:.2f}")
        else:
            print(f"    Open: {open_price} | High: {high_price} | Low: {low_price}")
            
        print(f"    Volume: {price_data['volume']}")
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
    print("Working GOLD Price Tracker - Real-time GOLD Data using Free APIs")
    print("=" * 65)
    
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