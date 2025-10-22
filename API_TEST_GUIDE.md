# 🧪 API Keys Test Script

## Quick Test Commands

### After adding your API keys to `.env`:

```bash
# Run comprehensive API test
python test_api_keys.py

# Or make it executable and run directly
./test_api_keys.py
```

## What the Test Script Checks

### 1. **Environment File Test**
- ✅ Verifies `.env` file exists
- ✅ Checks that placeholder values are replaced with real keys
- ❌ Fails if any keys still have placeholder values

### 2. **Alpaca API Test**
- ✅ Tests connection to Alpaca trading API
- ✅ Verifies account access and permissions
- ✅ Shows account status, buying power, portfolio value
- ✅ Tests market data access
- ❌ Fails if API keys are invalid or account issues

### 3. **OpenRouter API Test**
- ✅ Tests connection to OpenRouter
- ✅ Verifies access to Claude Haiku (cheapest model)
- ✅ Tests additional models: Claude Sonnet, GPT-4, Claude Opus
- ✅ Shows AI response to verify functionality
- ❌ Fails if API key is invalid or insufficient credits

### 4. **Trading Bot Integration Test**
- ✅ Tests AI Decision Engine initialization
- ✅ Tests Trading Bot initialization
- ✅ Tests Data Collector initialization
- ❌ Fails if any components can't initialize

### 5. **Full AI Analysis Test**
- ✅ Runs actual AI analysis on AAPL stock
- ✅ Tests complete AI decision-making pipeline
- ✅ Shows AI-generated trading decisions
- ❌ Fails if AI analysis pipeline has issues

### 6. **Main Application Test**
- ✅ Tests configuration loading
- ✅ Tests bot configuration creation
- ✅ Tests scheduler initialization
- ❌ Fails if main application components have issues

## Expected Output

### ✅ **Success Example:**
```
🧪 API Keys Test Suite
==================================================
🔍 Testing .env file...
✅ .env file looks good!

🔌 Testing Alpaca API connection...
✅ Alpaca connection successful!
   - Account: ABC12345
   - Status: ACTIVE
   - Buying Power: $1,000.00
   - Portfolio Value: $1,000.00
   - Market Status: False
   - Next Open: 2024-10-22 13:30:00+00:00
   - Next Close: 2024-10-22 20:00:00+00:00

🤖 Testing OpenRouter API connection...
✅ OpenRouter connection successful!
   - Model: anthropic/claude-3-haiku
   - Response: Hello! I'm ready to help.
   - Testing additional models...
     ✅ anthropic/claude-3-sonnet
     ✅ openai/gpt-4
     ✅ anthropic/claude-3-opus

🤖 Testing Trading Bot Integration...
   - Testing AI Decision Engine...
     ✅ AIDecisionEngine initialized
   - Testing Trading Bot...
     ✅ EarningsTradingBot initialized
   - Testing Data Collector...
     ✅ DataCollector initialized
✅ Trading Bot Integration successful!

🧠 Testing Full AI Analysis...
   - Running AI analysis on AAPL...
     ✅ AI generated 2 trading decisions
       Decision 1: AAPL buy_call strike $150.0 confidence 0.75
       Decision 2: AAPL buy_put strike $145.0 confidence 0.65
✅ Full AI Analysis test completed!

🚀 Testing Main Application...
   ✅ Configuration loaded
   ✅ Created 3 bot configurations
   ✅ TradingScheduler initialized
✅ Main Application test successful!

==================================================
📊 Test Results Summary:
==================================================
Environment File        ✅ PASSED
Alpaca Connection       ✅ PASSED
OpenRouter Connection   ✅ PASSED
Trading Bot Integration ✅ PASSED
Full AI Analysis        ✅ PASSED
Main Application        ✅ PASSED

Overall: 6/6 tests passed

🎉 All tests passed! Your trading bot is ready!

🚀 Next steps:
   python main.py --mode manual --session pre_earnings
   ./start_trading_tomorrow.sh
```

### ❌ **Failure Example:**
```
🧪 API Keys Test Suite
==================================================
🔍 Testing .env file...
❌ API key issues found:
   - Alpaca API key not configured
   - OpenRouter API key not configured

==================================================
📊 Test Results Summary:
==================================================
Environment File        ❌ FAILED
Alpaca Connection       ❌ FAILED
OpenRouter Connection   ❌ FAILED
Trading Bot Integration ❌ FAILED
Full AI Analysis        ❌ FAILED
Main Application        ❌ FAILED

Overall: 0/6 tests passed

⚠️  6 test(s) failed. Please check the errors above.

🔧 Common fixes:
   - Verify API keys are correct in .env file
   - Check API key permissions
   - Ensure sufficient credits/balance
   - Check internet connection
```

## Troubleshooting

### If Alpaca Test Fails:
- Check API keys are correct
- Verify account is active
- Ensure paper trading is enabled
- Check account has sufficient balance

### If OpenRouter Test Fails:
- Verify API key is correct
- Check account has sufficient credits
- Ensure model access permissions
- Check internet connection

### If AI Analysis Test Fails:
- Usually indicates OpenRouter issues
- Check model availability
- Verify API key permissions
- Check rate limits

## Ready to Trade!

Once all tests pass, your autonomous AI trading bot is ready:

```bash
# Start trading tomorrow morning
./start_trading_tomorrow.sh

# Or run manual test
python main.py --mode manual --session pre_earnings
```
