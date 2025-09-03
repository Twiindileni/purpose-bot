#!/usr/bin/env python3
"""
Advanced GOLD Price Tracker - Real-time XAUUSD price data with alerts
Author: Your Name
Description: This script fetches real-time GOLD (XAUUSD) price data from TradingView
             with customizable price alerts and technical analysis
"""

import time
import datetime
import json
import os
from tradingview_ta import TA_Handler, Interval
import sys

class GoldPriceTracker:
    def __init__(self):
        """Initialize the Gold Price Tracker with default settings"""
        self.alerts = []
        self.price_history = []
        self.max_history = 100  # Keep last 100 price points
        self.alert_file = "gold_alerts.json"
        self.load_alerts()
    
    def load_alerts(self):
        """Load saved alerts from file"""
        try:
            if os.path.exists(self.alert_file):
                with open(self.alert_file, 'r') as f:
                    self.alerts = json.load(f)
                print(f"Loaded {len(self.alerts)} saved alerts")
        except Exception as e:
            print(f"Error loading alerts: {e}")
            self.alerts = []
    
    def save_alerts(self):
        """Save alerts to file"""
        try:
            with open(self.alert_file, 'w') as f:
                json.dump(self.alerts, f, indent=2)
        except Exception as e:
            print(f"Error saving alerts: {e}")
    
    def add_alert(self, price, condition, description=""):
        """
        Add a price alert
        Args:
            price: Target price level
            condition: 'above' or 'below'
            description: Optional description for the alert
        """
        alert = {
            'id': len(self.alerts) + 1,
            'price': price,
            'condition': condition,
            'description': description,
            'active': True,
            'triggered': False
        }
        self.alerts.append(alert)
        self.save_alerts()
        print(f"Alert added: {condition} ${price:.2f} - {description}")
    
    def remove_alert(self, alert_id):
        """Remove an alert by ID"""
        self.alerts = [alert for alert in self.alerts if alert['id'] != alert_id]
        self.save_alerts()
        print(f"Alert {alert_id} removed")
    
    def check_alerts(self, current_price):
        """Check if any alerts should be triggered"""
        for alert in self.alerts:
            if not alert['active'] or alert['triggered']:
                continue
                
            triggered = False
            if alert['condition'] == 'above' and current_price >= alert['price']:
                triggered = True
            elif alert['condition'] == 'below' and current_price <= alert['price']:
                triggered = True
            
            if triggered:
                alert['triggered'] = True
                timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                print(f"\n🚨 ALERT TRIGGERED [{timestamp}] 🚨")
                print(f"GOLD price is {alert['condition']} ${alert['price']:.2f}")
                print(f"Current price: ${current_price:.2f}")
                print(f"Description: {alert['description']}")
                print("=" * 60)
    
    def get_gold_price(self):
        """
        Fetch real-time GOLD (XAUUSD) price data from TradingView
        Returns: Dictionary containing price information or None if error
        """
        try:
            # Create a TradingView handler for XAUUSD (GOLD)
            # Using FOREXCOM exchange which is more reliable for forex pairs
            handler = TA_Handler(
                symbol="XAUUSD",
                exchange="FOREXCOM",
                screener="forex",
                interval=Interval.INTERVAL_1_MINUTE,
                timeout=10
            )
            
            # Get the analysis data
            analysis = handler.get_analysis()
            
            # Extract price data
            price_data = {
                'price': analysis.indicators['close'],
                'open': analysis.indicators.get('open', 'N/A'),
                'high': analysis.indicators.get('high', 'N/A'),
                'low': analysis.indicators.get('low', 'N/A'),
                'volume': analysis.indicators.get('volume', 'N/A'),
                'recommendation': analysis.summary['RECOMMENDATION'],
                'timestamp': datetime.datetime.now()
            }
            
            # Add to price history
            self.price_history.append(price_data)
            if len(self.price_history) > self.max_history:
                self.price_history.pop(0)
            
            return price_data
            
        except Exception as e:
            print(f"Error fetching price data: {e}")
            return None
    
    def print_price_with_timestamp(self, price_data):
        """Print the price data with a formatted timestamp"""
        if price_data:
            timestamp = price_data['timestamp'].strftime("%Y-%m-%d %H:%M:%S")
            print(f"[{timestamp}] GOLD (XAUUSD): ${price_data['price']:.2f}")
            print(f"    Open: ${price_data['open']:.2f} | High: ${price_data['high']:.2f} | Low: ${price_data['low']:.2f}")
            print(f"    Recommendation: {price_data['recommendation']}")
            
            # Check alerts
            self.check_alerts(price_data['price'])
            
            print("-" * 60)
    
    def show_alerts(self):
        """Display all active alerts"""
        if not self.alerts:
            print("No alerts configured")
            return
        
        print("\nCurrent Alerts:")
        print("-" * 40)
        for alert in self.alerts:
            status = "ACTIVE" if alert['active'] and not alert['triggered'] else "TRIGGERED" if alert['triggered'] else "INACTIVE"
            print(f"ID: {alert['id']} | {alert['condition'].upper()} ${alert['price']:.2f} | {status}")
            if alert['description']:
                print(f"    Description: {alert['description']}")
        print("-" * 40)
    
    def continuous_tracking(self, interval_seconds=30):
        """Continuously track GOLD price with alerts"""
        print(f"Starting GOLD price tracking with alerts... (Updates every {interval_seconds} seconds)")
        print("Press Ctrl+C to stop")
        print("=" * 60)
        
        try:
            while True:
                price_data = self.get_gold_price()
                
                if price_data:
                    self.print_price_with_timestamp(price_data)
                else:
                    print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Failed to fetch price data")
                
                time.sleep(interval_seconds)
                
        except KeyboardInterrupt:
            print("\nPrice tracking stopped by user.")
            sys.exit(0)
    
    def manage_alerts_menu(self):
        """Menu for managing price alerts"""
        while True:
            print("\nAlert Management:")
            print("1. View all alerts")
            print("2. Add new alert")
            print("3. Remove alert")
            print("4. Back to main menu")
            
            choice = input("\nEnter your choice (1-4): ").strip()
            
            if choice == '1':
                self.show_alerts()
            elif choice == '2':
                try:
                    price = float(input("Enter target price (e.g., 2000.50): "))
                    condition = input("Enter condition (above/below): ").lower()
                    if condition not in ['above', 'below']:
                        print("Condition must be 'above' or 'below'")
                        continue
                    description = input("Enter description (optional): ")
                    self.add_alert(price, condition, description)
                except ValueError:
                    print("Please enter a valid price")
            elif choice == '3':
                self.show_alerts()
                try:
                    alert_id = int(input("Enter alert ID to remove: "))
                    self.remove_alert(alert_id)
                except ValueError:
                    print("Please enter a valid alert ID")
            elif choice == '4':
                break
            else:
                print("Invalid choice. Please try again.")

def main():
    """Main function with enhanced menu system"""
    tracker = GoldPriceTracker()
    
    print("Advanced GOLD Price Tracker - Real-time XAUUSD Data with Alerts")
    print("=" * 60)
    
    while True:
        print("\nChoose an option:")
        print("1. Single price check")
        print("2. Continuous tracking (30-second intervals)")
        print("3. Continuous tracking (custom interval)")
        print("4. Manage price alerts")
        print("5. Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == '1':
            print("Fetching current GOLD price...")
            price_data = tracker.get_gold_price()
            if price_data:
                tracker.print_price_with_timestamp(price_data)
            else:
                print("Failed to fetch price data")
        elif choice == '2':
            tracker.continuous_tracking(30)
        elif choice == '3':
            try:
                interval = int(input("Enter interval in seconds (e.g., 60): "))
                if interval < 5:
                    print("Interval must be at least 5 seconds to avoid rate limiting")
                    continue
                tracker.continuous_tracking(interval)
            except ValueError:
                print("Please enter a valid number")
        elif choice == '4':
            tracker.manage_alerts_menu()
        elif choice == '5':
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main() 