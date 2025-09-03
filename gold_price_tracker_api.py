#!/usr/bin/env python3
"""
GOLD Price Tracker - Real-time XAUUSD price data using free APIs
Author: Your Name
Description: This script fetches real-time GOLD (XAUUSD) price data using free financial APIs
"""

import time
import datetime
import requests
import json
import sys

def get_gold_price_alpha_vantage():
    """
    Fetch GOLD price using Alpha Vantage API (free tier)
    Returns: Dictionary containing price information or None if error
    """
    try:
        # Alpha Vantage API endpoint for GOLD
        url = "https://www.alphavantage.co/query"
        params = {
            "function": "CURRENCY_EXCHANGE_RATE",
            "from_currency": "XAU",
            "to_currency": "USD",
            "apikey": "demo"  # Using demo key for testing
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        if "Realtime Currency Exchange Rate" in data:
            exchange_rate = data["Realtime Currency Exchange Rate"]
            current_price = float(exchange_rate["5. Exchange Rate"])
            
            price_data = {
                'price': current_price,
                'open': 'N/A',
                'high': 'N/A',
                'low': 'N/A',
                'volume': 'N/A',
                'recommendation': 'N/A',
                'timestamp': datetime.datetime.now(),
                'source': 'Alpha Vantage API'
            }
            
            return price_data
        else:
            raise Exception("No exchange rate data found")
            
    except Exception as e:
        print(f"Alpha Vantage API error: {e}")
        return None

def get_gold_price_frankfurter():
    """
    Fetch GOLD price using Frankfurter API (completely free, no API key needed)
    Returns: Dictionary containing price information or None if error
    """
    try:
        # Frankfurter API endpoint for GOLD (XAU to USD)
        url = "https://api.frankfurter.app/latest"
        params = {
            "from": "XAU",
            "to": "USD"
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        if "rates" in data and "USD" in data["rates"]:
            current_price = data["rates"]["USD"]
            
            price_data = {
                'price': current_price,
                'open': 'N/A',
                'high': 'N/A',
                'low': 'N/A',
                'volume': 'N/A',
                'recommendation': 'N/A',
                'timestamp': datetime.datetime.now(),
                'source': 'Frankfurter API'
            }
            
            return price_data
        else:
            raise Exception("No exchange rate data found")
            
    except Exception as e:
        print(f"Frankfurter API error: {e}")
        return None

def get_gold_price_exchangerate():
    """
    Fetch GOLD price using ExchangeRate-API (free tier)
    Returns: Dictionary containing price information or None if error
    """
    try:
        # ExchangeRate-API endpoint
        url = "https://api.exchangerate-api.com/v4/latest/XAU"
        
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        if "rates" in data and "USD" in data["rates"]:
            current_price = data["rates"]["USD"]
            
            price_data = {
                'price': current_price,
                'open': 'N/A',
                'high': 'N/A',
                'low': 'N/A',
                'volume': 'N/A',
                'recommendation': 'N/A',
                'timestamp': datetime.datetime.now(),
                'source': 'ExchangeRate-API'
            }
            
            return price_data
        else:
            raise Exception("No exchange rate data found")
            
    except Exception as e:
        print(f"ExchangeRate-API error: {e}")
        return None

def get_gold_price():
    """
    Fetch real-time GOLD (XAUUSD) price data using multiple free APIs
    Returns: Dictionary containing price information or None if error
    """
    # Try multiple APIs in order of preference
    apis = [
        ("Frankfurter API", get_gold_price_frankfurter),
        ("ExchangeRate-API", get_gold_price_exchangerate),
        ("Alpha Vantage API", get_gold_price_alpha_vantage)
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
        print(f"[{timestamp}] GOLD (XAUUSD): ${price_data['price']:.2f}")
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
    print("GOLD Price Tracker - Real-time XAUUSD Data using Free APIs")
    print("=" * 60)
    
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