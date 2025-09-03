# GOLD Price Tracker - Real-time GOLD Data
run the bot command: python3 gold_price_tracker_signals.py

enhanced

python3 gold_price_tracker_ultra_signals.py

A Python script that fetches real-time GOLD price data using free financial APIs. This is a reliable alternative to TradingView since TradingView doesn't provide a public API for free users.

## Features

- ✅ **Real-time GOLD price data** from Yahoo Finance API
- ✅ **No API keys required** - uses free public APIs
- ✅ **Timestamped price updates** with detailed information
- ✅ **Continuous monitoring** with customizable intervals
- ✅ **Multiple API fallbacks** for reliability
- ✅ **Simple and beginner-friendly** code with detailed comments
- ✅ **Works without any paid subscriptions**

## Installation


### Prerequisites

- Python 3.7 or higher
- Internet connection

### Step 1: Install Python Dependencies

```bash
# Install required packages
pip install -r requirements.txt
```

Or install manually:
```bash
pip install requests beautifulsoup4
```

### Step 2: Run the Script

#### Working Version (Recommended):
```bash
python3 gold_price_tracker_working.py
```

#### Other Versions (for reference):
```bash
# Basic version (TradingView API - may not work)
python3 gold_price_tracker.py

# Advanced version with alerts (TradingView API - may not work)
python3 gold_price_tracker_advanced.py

# Alternative version (multiple exchanges - may not work)
python3 gold_price_tracker_alternative.py

# Web scraping version (may not work)
python3 gold_price_tracker_web.py

# API version (may not work)
python3 gold_price_tracker_api.py
```

## Usage

### Working Script (`gold_price_tracker_working.py`)

1. **Single Price Check**: Get current GOLD price once
2. **Continuous Tracking (30s)**: Monitor price every 30 seconds
3. **Continuous Tracking (Custom)**: Set your own interval
4. **Exit**: Close the program

## Sample Output

```
Working GOLD Price Tracker - Real-time GOLD Data using Free APIs
=================================================================

Choose an option:
1. Single price check
2. Continuous tracking (30-second intervals)
3. Continuous tracking (custom interval)
4. Exit

Enter your choice (1-4): 1
Fetching current GOLD price...
Trying Yahoo Finance API...
✅ Success! Using Yahoo Finance API
[2025-07-28 09:32:21] GOLD: $3338.90
    Open: N/A | High: 3345.4 | Low: 3303.0
    Volume: 38445
    Source: Yahoo Finance API
------------------------------------------------------------
```

## Technical Details

### Data Source
- **Primary API**: Yahoo Finance API (free, no API key required)
- **Symbol**: GC=F (Gold Futures)
- **Fallback APIs**: Metals-API, Finnhub API
- **Update Interval**: Configurable (minimum 5 seconds)

### What You Get
- Current price (real-time)
- Open, High, Low prices (when available)
- Volume data
- Timestamp for each update
- Source API information

### Rate Limiting
- Minimum interval: 5 seconds (to avoid overwhelming APIs)
- Recommended interval: 30-60 seconds for continuous monitoring

## Why Not TradingView?

TradingView doesn't provide a public API for free users. The `tradingview_ta` library we initially tried has limitations:

1. **No public API**: TradingView requires paid subscriptions for API access
2. **Library limitations**: The `tradingview_ta` library doesn't work reliably with forex symbols
3. **Rate limiting**: Even if it worked, it would be heavily rate-limited

## Alternative Solutions

We've created multiple versions to show different approaches:

1. **`gold_price_tracker_working.py`** ✅ **WORKING** - Uses Yahoo Finance API
2. **`gold_price_tracker.py`** ❌ - TradingView API (doesn't work)
3. **`gold_price_tracker_advanced.py`** ❌ - TradingView API with alerts (doesn't work)
4. **`gold_price_tracker_alternative.py`** ❌ - Multiple exchanges (doesn't work)
5. **`gold_price_tracker_web.py`** ❌ - Web scraping (unreliable)
6. **`gold_price_tracker_api.py`** ❌ - Currency APIs (don't support GOLD)

## Troubleshooting

### Common Issues

1. **"All APIs failed"**
   - Check your internet connection
   - APIs might be temporarily unavailable
   - Try again in a few minutes

2. **"ModuleNotFoundError: No module named 'requests'"**
   - Run: `pip install requests`
   - Or: `pip install -r requirements.txt`

3. **Slow response times**
   - Increase the update interval (e.g., 60 seconds instead of 30)
   - Check your internet speed

4. **No price data showing**
   - Markets might be closed (futures markets have specific hours)
   - Try during active trading hours

### Market Hours
Gold futures (GC=F) are most active during:
- **US Trading Hours**: 9:30 AM - 4:00 PM EST
- **Extended Hours**: 6:00 PM - 5:00 PM EST (next day)

## File Structure

```
tradeview/
├── gold_price_tracker_working.py    # ✅ WORKING VERSION (Recommended)
├── gold_price_tracker.py            # ❌ TradingView API version
├── gold_price_tracker_advanced.py   # ❌ Advanced TradingView version
├── gold_price_tracker_alternative.py # ❌ Alternative exchanges version
├── gold_price_tracker_web.py        # ❌ Web scraping version
├── gold_price_tracker_api.py        # ❌ Currency APIs version
├── requirements.txt                 # Python dependencies
├── README.md                        # This file
└── install.sh                       # Installation script
```

## Customization

### Adding More Symbols
To track other assets, modify the Yahoo Finance symbol:
```python
# For Silver
url = "https://query1.finance.yahoo.com/v8/finance/chart/SI=F"

# For Oil
url = "https://query1.finance.yahoo.com/v8/finance/chart/CL=F"

# For Bitcoin
url = "https://query1.finance.yahoo.com/v8/finance/chart/BTC-USD"
```

### Adding Price Alerts
You can extend the working version to include price alerts by adding:
- Price comparison logic
- Notification systems (email, SMS, desktop notifications)
- Alert storage in JSON files

## Future Enhancements

The working code can be easily extended to add:
- Email/SMS notifications for alerts
- Price charts and graphs
- Multiple asset tracking
- Trading signals and indicators
- Data export to CSV/Excel
- Web interface

## Legal Notice

This script is for educational and personal use only. It uses publicly available data from free APIs. Please respect the APIs' terms of service and don't make excessive requests.

## Support

If you encounter issues:
1. Use the **working version** (`gold_price_tracker_working.py`)
2. Check the troubleshooting section above
3. Verify your Python version (3.7+)
4. Ensure all dependencies are installed
5. Check your internet connection

## License

This project is open source and available under the MIT License. 
