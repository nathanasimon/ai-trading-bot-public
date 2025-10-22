#!/usr/bin/env python3
"""
Test script to verify all API keys are working correctly.
Run this after adding your API keys to .env file.
"""

import os
import sys
import asyncio
import httpx
from pathlib import Path

def test_env_file():
    """Test if .env file exists and has real API keys."""
    print("🔍 Testing .env file...")
    
    env_path = Path(".env")
    if not env_path.exists():
        print("❌ .env file not found!")
        return False
    
    with open(env_path, 'r') as f:
        content = f.read()
    
    # Check for placeholder values
    issues = []
    if "your_alpaca_api_key_here" in content:
        issues.append("Alpaca API key not configured")
    if "your_alpaca_secret_key_here" in content:
        issues.append("Alpaca Secret key not configured")
    if "your_openrouter_api_key_here" in content:
        issues.append("OpenRouter API key not configured")
    
    if issues:
        print("❌ API key issues found:")
        for issue in issues:
            print(f"   - {issue}")
        return False
    
    print("✅ .env file looks good!")
    return True

def test_alpaca_connection():
    """Test Alpaca API connection."""
    print("\n🔌 Testing Alpaca API connection...")
    
    try:
        from config.settings import TradingConfig
        config = TradingConfig.from_env()
        
        from alpaca.trading.client import TradingClient
        
        trading_client = TradingClient(
            api_key=config.alpaca_api_key,
            secret_key=config.alpaca_secret_key,
            paper=True  # Use paper trading
        )
        
        # Test account access
        account = trading_client.get_account()
        print(f"✅ Alpaca connection successful!")
        print(f"   - Account: {account.id}")
        print(f"   - Status: {account.status}")
        print(f"   - Buying Power: ${float(account.buying_power):,.2f}")
        print(f"   - Portfolio Value: ${float(account.portfolio_value):,.2f}")
        
        # Test market data access
        try:
            from alpaca.data.historical import StockHistoricalDataClient
            from alpaca.data.requests import StockLatestQuoteRequest
            
            data_client = StockHistoricalDataClient(
                api_key=config.alpaca_api_key,
                secret_key=config.alpaca_secret_key
            )
            
            # Test getting a quote
            quote_request = StockLatestQuoteRequest(symbol_or_symbols=["AAPL"])
            quotes = data_client.get_stock_latest_quote(quote_request)
            print(f"   - Market Data: ✅ Working (AAPL quote: ${quotes['AAPL'].ask_price})")
            
        except Exception as e:
            print(f"   ⚠️  Market data test failed: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Alpaca connection failed: {e}")
        return False

async def test_openrouter_connection():
    """Test OpenRouter API connection."""
    print("\n🤖 Testing OpenRouter API connection...")
    
    try:
        from config.settings import TradingConfig
        config = TradingConfig.from_env()
        
        async with httpx.AsyncClient() as client:
            # Test with Claude Haiku (cheapest model)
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
                    "messages": [{"role": "user", "content": "Hello! Just testing the connection."}],
                    "max_tokens": 10
                },
                timeout=15.0
            )
            
            if response.status_code == 200:
                data = response.json()
                content = data["choices"][0]["message"]["content"]
                print(f"✅ OpenRouter connection successful!")
                print(f"   - Model: anthropic/claude-3-haiku")
                print(f"   - Response: {content.strip()}")
                
                # Test multiple models
                models_to_test = [
                    "anthropic/claude-3-sonnet",
                    "openai/gpt-4",
                    "anthropic/claude-3-opus"
                ]
                
                print(f"   - Testing additional models...")
                for model in models_to_test:
                    try:
                        test_response = await client.post(
                            "https://openrouter.ai/api/v1/chat/completions",
                            headers={
                                "Authorization": f"Bearer {config.openrouter_api_key}",
                                "Content-Type": "application/json",
                                "HTTP-Referer": "https://trading-bot.local",
                                "X-Title": "AI Trading Bot"
                            },
                            json={
                                "model": model,
                                "messages": [{"role": "user", "content": "Test"}],
                                "max_tokens": 5
                            },
                            timeout=10.0
                        )
                        
                        if test_response.status_code == 200:
                            print(f"     ✅ {model}")
                        else:
                            print(f"     ⚠️  {model} - Status: {test_response.status_code}")
                            
                    except Exception as e:
                        print(f"     ⚠️  {model} - Error: {str(e)[:50]}...")
                
                return True
            else:
                print(f"❌ OpenRouter API error: {response.status_code}")
                print(f"   Response: {response.text}")
                return False
                
    except Exception as e:
        print(f"❌ OpenRouter connection failed: {e}")
        return False

def test_trading_bot_integration():
    """Test the trading bot with real API keys."""
    print("\n🤖 Testing Trading Bot Integration...")
    
    try:
        from config.settings import TradingConfig, BotConfig
        from utils.ai_decision_engine import AIDecisionEngine
        from bots.earnings_bot import EarningsTradingBot
        
        # Load configuration
        config = TradingConfig.from_env()
        bot_config = BotConfig(
            bot_name="Test_Bot",
            ai_model="anthropic/claude-3-haiku",
            strategy="autonomous_trading"
        )
        
        # Test AI decision engine
        print("   - Testing AI Decision Engine...")
        ai_engine = AIDecisionEngine(openrouter_api_key=config.openrouter_api_key)
        print("     ✅ AIDecisionEngine initialized")
        
        # Test trading bot
        print("   - Testing Trading Bot...")
        bot = EarningsTradingBot(config, bot_config)
        print("     ✅ EarningsTradingBot initialized")
        
        # Test data collector
        print("   - Testing Data Collector...")
        from utils.data_collector import DataCollector
        collector = DataCollector()
        print("     ✅ DataCollector initialized")
        
        print("✅ Trading Bot Integration successful!")
        return True
        
    except Exception as e:
        print(f"❌ Trading Bot Integration failed: {e}")
        return False

async def test_full_ai_analysis():
    """Test a full AI analysis with real API keys."""
    print("\n🧠 Testing Full AI Analysis...")
    
    try:
        from config.settings import TradingConfig
        from utils.ai_decision_engine import AIDecisionEngine
        
        config = TradingConfig.from_env()
        ai_engine = AIDecisionEngine(openrouter_api_key=config.openrouter_api_key)
        
        print("   - Running AI analysis on AAPL...")
        decisions = await ai_engine.analyze_and_decide("AAPL", "anthropic/claude-3-haiku")
        
        if decisions:
            print(f"     ✅ AI generated {len(decisions)} trading decisions")
            for i, decision in enumerate(decisions[:2]):  # Show first 2
                print(f"       Decision {i+1}: {decision.symbol} {decision.action} "
                      f"strike ${decision.strike_price} confidence {decision.confidence:.2f}")
        else:
            print("     ⚠️  AI generated no trading decisions (this is normal)")
        
        print("✅ Full AI Analysis test completed!")
        return True
        
    except Exception as e:
        print(f"❌ Full AI Analysis failed: {e}")
        return False

def test_main_application():
    """Test the main application."""
    print("\n🚀 Testing Main Application...")
    
    try:
        # Test configuration loading
        from config.settings import TradingConfig
        config = TradingConfig.from_env()
        print("   ✅ Configuration loaded")
        
        # Test bot creation
        from main import create_example_bot_configs
        bot_configs = create_example_bot_configs()
        print(f"   ✅ Created {len(bot_configs)} bot configurations")
        
        # Test scheduler creation
        from utils.scheduler import TradingScheduler
        scheduler = TradingScheduler(config, bot_configs)
        print("   ✅ TradingScheduler initialized")
        
        print("✅ Main Application test successful!")
        return True
        
    except Exception as e:
        print(f"❌ Main Application test failed: {e}")
        return False

async def main():
    """Run all tests."""
    print("🧪 API Keys Test Suite")
    print("=" * 50)
    
    tests = [
        ("Environment File", test_env_file),
        ("Alpaca Connection", test_alpaca_connection),
        ("OpenRouter Connection", test_openrouter_connection),
        ("Trading Bot Integration", test_trading_bot_integration),
        ("Full AI Analysis", test_full_ai_analysis),
        ("Main Application", test_main_application),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            if asyncio.iscoroutinefunction(test_func):
                result = await test_func()
            else:
                result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name:<25} {status}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Your trading bot is ready!")
        print("\n🚀 Next steps:")
        print("   python main.py --mode manual --session pre_earnings")
        print("   ./start_trading_tomorrow.sh")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please check the errors above.")
        print("\n🔧 Common fixes:")
        print("   - Verify API keys are correct in .env file")
        print("   - Check API key permissions")
        print("   - Ensure sufficient credits/balance")
        print("   - Check internet connection")
    
    return passed == total

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
