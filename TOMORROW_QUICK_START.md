# 🚀 Tomorrow Morning Setup - Quick Guide

## ⚡ **5-Minute Setup**

```bash
# 1. Activate environment
source venv/bin/activate

# 2. Test everything works
python test_api_keys.py

# 3. Start trading
./start_trading_tomorrow.sh
```

## 🎯 **What This Bot Does**

- **7 AI Models**: Claude Sonnet 4.5, GPT-5 Pro, Grok 4 Fast, Gemini 2.5 Flash, DeepSeek V3, Qwen3 Max, Mistral Large
- **Complete Autonomy**: AI chooses stocks, strategies, position sizes, risk - NO human constraints
- **Real Trading**: Connected to Alpaca paper trading
- **Live Tracking**: Every decision logged to SQLite database

## 📊 **Key Commands**

```bash
# Test individual models
python main.py --mode manual --session market_analysis --bots Grok_4_Fast_Bot

# Test multiple models
python main.py --mode manual --session market_analysis --bots Grok_4_Fast_Bot DeepSeek_Chat_V3_Bot

# Live monitoring
python live_monitor.py --mode monitor

# Performance report
python live_monitor.py --mode report
```

## 🔧 **Configuration**

**Required API Keys** (in `.env`):
- `ALPACA_API_KEY` - Paper trading
- `ALPACA_SECRET_KEY` - Paper trading  
- `OPENROUTER_API_KEY` - All AI models

## 🎯 **Tomorrow Morning**

1. **Run**: `./start_trading_tomorrow.sh`
2. **Choose**: Market Analysis → Trading Session → Full Session
3. **Monitor**: `python live_monitor.py --mode monitor`
4. **Check**: `python live_monitor.py --mode report`

## ⚠️ **Important Notes**

- **AI Autonomy**: Don't add constraints - AI decides everything
- **Paper Trading**: Safe testing environment
- **Live Tracking**: All data saved to `data/performance.db`
- **Frontier Models**: Uses latest AI models (Claude 4.5, GPT-5, Grok 4, etc.)

**🎉 Ready to trade autonomously with AI!** 🤖📈
