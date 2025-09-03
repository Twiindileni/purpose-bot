#!/usr/bin/env python3
"""
Web Scraping GOLD Price Tracker - Real-time XAUUSD price data from TradingView
Author: Your Name
Description: This script fetches real-time GOLD (XAUUSD) price data by scraping TradingView's website
"""

import time
import datetime
import requests
from bs4 import BeautifulSoup
import re
import sys

def get_gold_price():
    """
    Fetch real-time GOLD (XAUUSD) price data by scraping TradingView
    Returns: Dictionary containing price information or None if error
    """
    try:
        # TradingView GOLD page URL
        url = "https://www.tradingview.com/symbols/FOREXCOM-XAUUSD/"
        
        # Headers to mimic a real browser
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
        
        # Make the request
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        # Parse the HTML
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Look for price data in the page
        # TradingView typically has price data in specific elements
        price_element = soup.find('div', {'class': 'tv-symbol-price-quote__value'})
        
        if not price_element:
            # Try alternative selectors
            price_element = soup.find('span', {'class': 'tv-symbol-price-quote__value'})
        
        if not price_element:
            # Try finding any element with price-like content
            price_pattern = r'\$[\d,]+\.?\d*'
            page_text = soup.get_text()
            price_match = re.search(price_pattern, page_text)
            
            if price_match:
                price_text = price_match.group()
                current_price = float(price_text.replace('$', '').replace(',', ''))
            else:
                raise Exception("Could not find price data on the page")
        else:
            # Extract price from the element
            price_text = price_element.get_text().strip()
            current_price = float(price_text.replace('$', '').replace(',', ''))
        
        # Create price data structure
        price_data = {
            'price': current_price,
            'open': 'N/A',  # Not easily available from basic scraping
            'high': 'N/A',  # Not easily available from basic scraping
            'low': 'N/A',   # Not easily available from basic scraping
            'volume': 'N/A', # Not easily available from basic scraping
            'recommendation': 'N/A', # Not easily available from basic scraping
            'timestamp': datetime.datetime.now(),
            'source': 'TradingView Web Scraping'
        }
        
        return price_data
        
    except Exception as e:
        print(f"Error fetching price data: {e}")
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
    print("Web Scraping GOLD Price Tracker - Real-time XAUUSD Data")
    print("=" * 55)
    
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