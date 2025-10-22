# AI-Powered Autonomous Trading Bot

An advanced autonomous AI trading system powered by the latest frontier models (Claude Sonnet 4.5, GPT-5 Pro, Grok 4 Fast, Gemini 2.5 Flash, DeepSeek V3, Qwen3 Max).

## 🔒 Repository Versions

- **Private Repository**: [ai-trading-bot](https://github.com/nathanasimon/ai-trading-bot) - For personal use
- **Public Repository**: [ai-trading-bot-public](https://github.com/nathanasimon/ai-trading-bot-public) - Open source version

## 🚀 Quick Start

```bash
# 1. Setup environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# 2. Configure API keys
cp config/env_template.txt .env
# Edit .env with your API keys

# 3. Test setup
python test_api_keys.py

# 4. Start trading tomorrow
./start_trading_tomorrow.sh
```

## 🎯 Features

- **Complete AI Autonomy**: AI chooses stocks, strategies, position sizes, risk
- **7 Frontier Models**: Latest AI models for diverse trading strategies
- **Real Trading**: Connected to Alpaca paper trading
- **Live Tracking**: Real-time performance monitoring and data logging
- **No Constraints**: AI has complete freedom to make all decisions

## 📊 Live Monitoring

```bash
# Real-time dashboard
python live_monitor.py --mode monitor

# Performance reports
python live_monitor.py --mode report

# Signal history
python live_monitor.py --mode signals --hours 24
```

## ⚠️ Important

- **Paper Trading Only**: Safe testing environment
- **API Keys Required**: Alpaca + OpenRouter
- **AI Autonomy**: Don't add human constraints
- **Live Tracking**: All data saved to SQLite database

## 📁 Project Structure

```
TradingBot/
├── bots/                    # Trading bot implementations
├── config/                  # Configuration files
├── utils/                   # Utility modules
├── data/                    # Performance database
├── logs/                    # Trading logs
├── main.py                  # Main application
├── live_monitor.py          # Live monitoring
├── dashboard.py             # Simple dashboard
├── test_api_keys.py         # API testing
└── start_trading_tomorrow.sh # Tomorrow setup
```

## 🎉 Ready for Autonomous AI Trading!

**Your AI trading bot has complete autonomy to make all trading decisions using the latest frontier models!** 🤖📈