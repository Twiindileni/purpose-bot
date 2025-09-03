#!/bin/bash

echo "=========================================="
echo "GOLD Price Tracker - Installation Script"
echo "=========================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.7 or higher first."
    echo "Visit: https://www.python.org/downloads/"
    exit 1
fi

# Check Python version
python_version=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
required_version="3.7"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "❌ Python version $python_version is too old. Please install Python 3.7 or higher."
    exit 1
fi

echo "✅ Python $python_version detected"

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install pip first."
    exit 1
fi

echo "✅ pip3 detected"

# Install dependencies
echo ""
echo "Installing Python dependencies..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed successfully!"
else
    echo "❌ Failed to install dependencies. Please try manually:"
    echo "   pip3 install -r requirements.txt"
    exit 1
fi

# Make scripts executable
chmod +x gold_price_tracker.py
chmod +x gold_price_tracker_advanced.py

echo ""
echo "=========================================="
echo "Installation Complete! 🎉"
echo "=========================================="
echo ""
echo "To run the basic version:"
echo "   python3 gold_price_tracker.py"
echo ""
echo "To run the advanced version (with alerts):"
echo "   python3 gold_price_tracker_advanced.py"
echo ""
echo "For more information, see README.md"
echo "" 