#!/bin/bash

# 🚀 AI Trading Bot - Complete Setup Script
# This script sets up everything needed to run the autonomous AI trading bot

set -e  # Exit on any error

echo "🤖 AI-Powered Autonomous Trading Bot Setup"
echo "=========================================="

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    echo "   Please install Python 3.8+ and try again."
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"

# Check if we're in the right directory
if [ ! -f "requirements.txt" ]; then
    echo "❌ requirements.txt not found. Please run this script from the TradingBot directory."
    exit 1
fi

echo "✅ TradingBot directory confirmed"

# Create virtual environment
echo "🔧 Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "🔧 Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "🔧 Installing dependencies..."
pip install -r requirements.txt

echo "✅ Dependencies installed"

# Create necessary directories
echo "🔧 Creating directories..."
mkdir -p data logs

echo "✅ Directories created"

# Setup environment file
echo "🔧 Setting up environment configuration..."
if [ ! -f ".env" ]; then
    if [ -f "config/env_template.txt" ]; then
        cp config/env_template.txt .env
        echo "✅ Environment file created from template"
        echo "⚠️  Please edit .env file with your API keys:"
        echo "   - ALPACA_API_KEY"
        echo "   - ALPACA_SECRET_KEY" 
        echo "   - OPENROUTER_API_KEY"
    else
        echo "❌ Environment template not found"
        exit 1
    fi
else
    echo "✅ Environment file already exists"
fi

# Make scripts executable
echo "🔧 Making scripts executable..."
chmod +x start_trading_tomorrow.sh
chmod +x live_monitor.py
chmod +x dashboard.py

echo "✅ Scripts made executable"

# Test the setup
echo "🧪 Testing setup..."
if python test_api_keys.py; then
    echo "✅ Setup test passed!"
else
    echo "⚠️  Setup test failed - this is normal if API keys aren't configured yet"
    echo "   Please configure your API keys in .env file and run:"
    echo "   python test_api_keys.py"
fi

echo ""
echo "🎉 Setup Complete!"
echo "=================="
echo ""
echo "Next steps:"
echo "1. Edit .env file with your API keys"
echo "2. Test setup: python test_api_keys.py"
echo "3. Start trading tomorrow: ./start_trading_tomorrow.sh"
echo ""
echo "📊 Available commands:"
echo "   ./start_trading_tomorrow.sh    - Start trading"
echo "   python live_monitor.py --mode monitor  - Live monitoring"
echo "   python live_monitor.py --mode report   - Performance report"
echo "   python dashboard.py            - Simple dashboard"
echo ""
echo "🤖 Your autonomous AI trading bot is ready!"
echo "📈 AI has complete freedom to make all trading decisions!"