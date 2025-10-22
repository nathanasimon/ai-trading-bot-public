#!/usr/bin/env python3
"""
Test script to verify trading bot configuration
"""

import os
import sys
from pathlib import Path

def test_configuration():
    """Test the configuration without requiring API keys."""
    print("🧪 Testing Trading Bot Configuration")
    print("=" * 50)
    
    try:
        # Test imports
        print("📦 Testing imports...")
        from config.settings import TradingConfig
        from utils.data_collector import DataCollector
        from utils.ai_decision_engine import AIDecisionEngine
        print("✅ All imports successful!")
        
        # Test configuration loading
        print("\n⚙️  Testing configuration...")
        config = TradingConfig.from_env()
        print(f"✅ Configuration loaded successfully!")
        print(f"   - Alpaca Base URL: {config.alpaca_base_url}")
        print(f"   - Initial Capital: ${config.initial_capital}")
        print(f"   - Pre-close Minutes: {config.pre_close_minutes}")
        print(f"   - Post-open Minutes: {config.post_open_minutes}")
        print(f"   - AI Models: Claude Sonnet, GPT-4, Claude Opus via OpenRouter")
        
        # Test data collector
        print("\n📊 Testing data collector...")
        collector = DataCollector()
        print("✅ DataCollector initialized successfully!")
        
        # Test AI decision engine
        print("\n🤖 Testing AI decision engine...")
        from utils.ai_decision_engine import AIDecisionEngine
        engine = AIDecisionEngine(openrouter_api_key="test_key")
        print("✅ AIDecisionEngine initialized successfully!")
        
        print("\n🎉 All tests passed! Your trading bot is ready to configure.")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        return False

def show_next_steps():
    """Show next steps for API setup."""
    print("\n📝 Next Steps:")
    print("1. Create a .env file with your API keys:")
    print("   cp config/env_template.txt .env")
    print("   # Then edit .env with your actual API keys")
    print()
    print("2. Get your API keys:")
    print("   🔑 Alpaca (Required): https://alpaca.markets/")
    print("   🤖 OpenRouter (Required): https://openrouter.ai/")
    print()
    print("3. Test with paper trading first:")
    print("   python3 main.py")
    print()
    print("4. Monitor logs:")
    print("   tail -f logs/trading_bot.log")

def main():
    """Main test function."""
    if test_configuration():
        show_next_steps()
    else:
        print("\n❌ Setup failed. Please check the error messages above.")
        sys.exit(1)

if __name__ == "__main__":
    main()

