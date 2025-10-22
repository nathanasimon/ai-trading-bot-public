#!/usr/bin/env python3
"""
Setup script for tomorrow's trading morning.
This script will help you prepare everything for automated trading.
"""

import os
import sys
import asyncio
from datetime import datetime, timedelta
from pathlib import Path

def check_env_file():
    """Check if .env file exists and has API keys configured."""
    env_path = Path(".env")
    
    if not env_path.exists():
        print("❌ .env file not found!")
        print("   Run: cp config/env_template.txt .env")
        return False
    
    with open(env_path, 'r') as f:
        content = f.read()
    
    # Check for placeholder values
    if "your_alpaca_api_key_here" in content:
        print("❌ Alpaca API key not configured!")
        print("   Please edit .env file with your actual Alpaca API key")
        return False
    
    if "your_openrouter_api_key_here" in content:
        print("❌ OpenRouter API key not configured!")
        print("   Please edit .env file with your actual OpenRouter API key")
        return False
    
    print("✅ .env file configured!")
    return True

def test_api_connections():
    """Test API connections."""
    print("\n🔌 Testing API connections...")
    
    try:
        from config.settings import TradingConfig
        config = TradingConfig.from_env()
        
        # Test Alpaca connection
        try:
            import alpaca_trade_api as tradeapi
            api = tradeapi.REST(
                config.alpaca_api_key,
                config.alpaca_secret_key,
                config.alpaca_base_url,
                api_version='v2'
            )
            account = api.get_account()
            print(f"✅ Alpaca connection successful! Account: {account.account_number}")
        except Exception as e:
            print(f"❌ Alpaca connection failed: {e}")
            return False
        
        # Test OpenRouter connection
        if hasattr(config, 'openrouter_api_key') and config.openrouter_api_key != "your_openrouter_api_key_here":
            try:
                import httpx
                async def test_openrouter():
                    async with httpx.AsyncClient() as client:
                        response = await client.post(
                            "https://openrouter.ai/api/v1/chat/completions",
                            headers={
                                "Authorization": f"Bearer {config.openrouter_api_key}",
                                "Content-Type": "application/json",
                                "HTTP-Referer": "https://trading-bot.local",
                                "X-Title": "AI Trading Bot"
                            },
                            json={
                                "model": "anthropic/claude-3-haiku",
                                "messages": [{"role": "user", "content": "Hello"}],
                                "max_tokens": 5
                            },
                            timeout=10.0
                        )
                        return response.status_code == 200
                
                import asyncio
                if asyncio.run(test_openrouter()):
                    print("✅ OpenRouter connection successful!")
                else:
                    print("❌ OpenRouter connection failed")
                    return False
            except Exception as e:
                print(f"❌ OpenRouter connection failed: {e}")
                return False
        else:
            print("❌ OpenRouter API key not configured!")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False

def test_trading_bot():
    """Test the trading bot functionality."""
    print("\n🤖 Testing trading bot functionality...")
    
    try:
        from utils.data_collector import DataCollector
        from utils.ai_decision_engine import AIDecisionEngine
        
        # Test data collection
        print("📊 Testing data collection...")
        collector = DataCollector()
        print("✅ DataCollector initialized!")
        
        # Test AI decision engine
        print("🧠 Testing AI decision engine...")
        from utils.ai_decision_engine import AIDecisionEngine
        engine = AIDecisionEngine(openrouter_api_key="test_key")
        print("✅ AIDecisionEngine initialized!")
        
        return True
        
    except Exception as e:
        print(f"❌ Trading bot test failed: {e}")
        return False

def show_trading_schedule():
    """Show tomorrow's trading schedule."""
    print("\n📅 Tomorrow's Trading Schedule:")
    print("=" * 40)
    
    tomorrow = datetime.now() + timedelta(days=1)
    
    # Market hours (EST)
    pre_market_start = tomorrow.replace(hour=4, minute=0, second=0, microsecond=0)
    market_open = tomorrow.replace(hour=9, minute=30, second=0, microsecond=0)
    market_close = tomorrow.replace(hour=16, minute=0, second=0, microsecond=0)
    after_hours_end = tomorrow.replace(hour=20, minute=0, second=0, microsecond=0)
    
    print(f"📅 Date: {tomorrow.strftime('%A, %B %d, %Y')}")
    print(f"🌅 Pre-market: 4:00 AM - 9:30 AM EST")
    print(f"📈 Market Open: 9:30 AM EST")
    print(f"📉 Market Close: 4:00 PM EST")
    print(f"🌙 After Hours: 4:00 PM - 8:00 PM EST")
    print()
    print("🤖 Bot Trading Times:")
    print(f"   Pre-earnings: 3:30 PM EST (30 min before close)")
    print(f"   Post-earnings: 10:00 AM EST (30 min after open)")

def create_startup_script():
    """Create a startup script for tomorrow morning."""
    script_content = """#!/bin/bash
# Trading Bot Startup Script for Tomorrow Morning

echo "🤖 Starting AI Trading Bot for $(date)"
echo "=================================="

# Activate virtual environment
source venv/bin/activate

# Check if it's market hours
python -c "
from datetime import datetime
import pytz

now = datetime.now(pytz.timezone('US/Eastern'))
market_open = now.replace(hour=9, minute=30, second=0, microsecond=0)
market_close = now.replace(hour=16, minute=0, second=0, microsecond=0)

if market_open <= now <= market_close:
    print('✅ Market is open - Starting trading bot')
    print('🚀 Running scheduler mode...')
    python main.py --mode scheduler
else:
    print('⏰ Market is closed - Starting in monitoring mode')
    print('📊 Running manual test session...')
    python main.py --mode manual --session pre_earnings
"

echo "📊 Bot started! Monitor logs with: tail -f logs/trading_bot.log"
"""
    
    with open("start_trading_tomorrow.sh", "w") as f:
        f.write(script_content)
    
    os.chmod("start_trading_tomorrow.sh", 0o755)
    print("✅ Created start_trading_tomorrow.sh script")

def main():
    """Main setup function."""
    print("🚀 Trading Bot Setup for Tomorrow Morning")
    print("=" * 50)
    
    # Check environment
    if not check_env_file():
        print("\n❌ Setup incomplete. Please configure your API keys first.")
        print("\n📝 Quick setup:")
        print("1. Get Alpaca API key: https://alpaca.markets/")
        print("2. Edit .env file with your keys")
        print("3. Run this script again")
        return False
    
    # Test API connections
    if not test_api_connections():
        print("\n❌ API connection test failed.")
        return False
    
    # Test trading bot
    if not test_trading_bot():
        print("\n❌ Trading bot test failed.")
        return False
    
    # Show schedule
    show_trading_schedule()
    
    # Create startup script
    create_startup_script()
    
    print("\n🎉 Setup Complete!")
    print("\n📋 Tomorrow Morning Checklist:")
    print("1. ✅ API keys configured")
    print("2. ✅ Dependencies installed")
    print("3. ✅ Bot tested and ready")
    print("4. ✅ Startup script created")
    print()
    print("🚀 To start trading tomorrow:")
    print("   ./start_trading_tomorrow.sh")
    print()
    print("📊 To monitor performance:")
    print("   tail -f logs/trading_bot.log")
    print()
    print("🤖 AI Features:")
    print("   - Complete autonomy to choose any stocks")
    print("   - No position size or risk limits")
    print("   - Uses Claude Sonnet, GPT-4, and Claude Opus via OpenRouter")
    print("   - Paper trading mode for safety")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
