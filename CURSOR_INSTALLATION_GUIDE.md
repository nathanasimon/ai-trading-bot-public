# 🤖 AI Trading Bot - Complete Installation Guide

## 📋 **For Cursor AI Assistant**

This document provides complete instructions for setting up the AI-Powered Autonomous Trading Bot. Follow these steps exactly to get everything working.

## 🎯 **Project Overview**

This is an **autonomous AI trading bot** with:
- **7 Frontier AI Models**: Claude Sonnet 4.5, GPT-5 Pro, Grok 4 Fast, Gemini 2.5 Flash, DeepSeek V3, Qwen3 Max, Mistral Large
- **Complete AI Autonomy**: AI chooses stocks, strategies, position sizes, risk - NO human constraints
- **Real Trading**: Connected to Alpaca paper trading
- **Live Tracking**: Real-time monitoring with SQLite database
- **Paper Trading**: Safe testing environment

## 🚀 **Step 1: Clone Repository**

```bash
# Clone the repository
git clone https://github.com/nathanasimon/ai-trading-bot-public.git
cd ai-trading-bot-public

# Or clone private version (if you have access)
# git clone https://github.com/nathanasimon/ai-trading-bot.git
# cd ai-trading-bot
```

## 🔧 **Step 2: Run Setup Script**

```bash
# Make setup script executable and run it
chmod +x setup.sh
./setup.sh
```

**The setup script will:**
- ✅ Create Python virtual environment
- ✅ Install all dependencies
- ✅ Create necessary directories
- ✅ Copy environment template
- ✅ Make scripts executable
- ✅ Test the setup

## 🔑 **Step 3: Configure API Keys**

**Required API Keys:**
1. **Alpaca API** (for paper trading)
2. **OpenRouter API** (for all AI models)

```bash
# Edit the environment file
nano .env
# or
code .env
```

**Add your API keys to `.env`:**
```bash
# Trading APIs
ALPACA_API_KEY=your_alpaca_api_key_here
ALPACA_SECRET_KEY=your_alpaca_secret_key_here
ALPACA_BASE_URL=https://paper-api.alpaca.markets

# AI APIs - OpenRouter for all models
OPENROUTER_API_KEY=your_openrouter_api_key_here

# Trading Configuration - Let AI decide everything
INITIAL_CAPITAL=1000

# Trading Schedule
PRE_CLOSE_MINUTES=30
POST_OPEN_MINUTES=30

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/trading_bot.log
```

## 🧪 **Step 4: Test Setup**

```bash
# Test all connections and setup
python test_api_keys.py
```

**Expected output:**
- ✅ Environment file looks good
- ✅ Alpaca connection successful
- ✅ OpenRouter connection successful
- ✅ Trading bot integration successful
- ✅ All tests passed

## 🎯 **Step 5: Test Individual Models**

```bash
# Test Grok 4 Fast (Elon's latest AI)
python main.py --mode manual --session market_analysis --bots Grok_4_Fast_Bot

# Test Claude Sonnet 4.5 (Latest Claude)
python main.py --mode manual --session market_analysis --bots Claude_Sonnet_4_5_Bot

# Test multiple models
python main.py --mode manual --session market_analysis --bots Grok_4_Fast_Bot DeepSeek_Chat_V3_Bot Mistral_Large_Bot
```

## 📊 **Step 6: Test Live Monitoring**

```bash
# Test live monitoring dashboard
python live_monitor.py --mode monitor

# Test performance report
python live_monitor.py --mode report

# Test signal history
python live_monitor.py --mode signals --hours 24

# Test simple dashboard
python dashboard.py
```

## 🚀 **Step 7: Start Trading Tomorrow**

```bash
# Use the automated setup script
./start_trading_tomorrow.sh
```

**Choose from menu:**
1. Market Analysis (analyze stocks, generate signals)
2. Trading Session (execute trades)
3. Full Session (analysis + trading)
4. Test Individual Model
5. Test Multiple Models

## 📁 **Project Structure**

```
ai-trading-bot/
├── README.md                    # Main documentation
├── setup.sh                     # Complete setup script
├── start_trading_tomorrow.sh    # Tomorrow morning script
├── live_monitor.py              # Live monitoring
├── dashboard.py                 # Simple dashboard
├── test_api_keys.py             # API testing
├── bots/                        # Trading bot implementations
│   ├── base_bot.py
│   └── earnings_bot.py
├── config/                      # Configuration files
│   ├── settings.py
│   └── env_template.txt
├── utils/                       # Utility modules
│   ├── ai_decision_engine.py
│   ├── data_collector.py
│   ├── live_monitor.py
│   └── scheduler.py
├── requirements.txt             # Python dependencies
└── .gitignore                   # Git ignore rules
```

## 🤖 **Available AI Models**

| Model | Description | Best For |
|-------|-------------|----------|
| **Grok_4_Fast_Bot** | Elon's latest AI | Real-time decisions |
| **Claude_Sonnet_4_5_Bot** | Latest Claude | Advanced reasoning |
| **GPT5_Pro_Bot** | Cutting-edge OpenAI | Cutting-edge analysis |
| **Gemini_2_5_Flash_Bot** | Ultra-fast Google | Ultra-fast trading |
| **DeepSeek_Chat_V3_Bot** | Mathematical precision | Quantitative analysis |
| **Qwen3_Max_Bot** | Alibaba's flagship | Comprehensive analysis |
| **Mistral_Large_Bot** | Efficient reasoning | Balanced performance |

## 📊 **Key Commands**

### **Trading Commands:**
```bash
# Market analysis only
python main.py --mode manual --session market_analysis

# Execute trades
python main.py --mode manual --session trading_session

# Full session
python main.py --mode manual --session full

# Specific models
python main.py --mode manual --session market_analysis --bots Grok_4_Fast_Bot
```

### **Monitoring Commands:**
```bash
# Live monitoring
python live_monitor.py --mode monitor

# Performance report
python live_monitor.py --mode report

# Signal history
python live_monitor.py --mode signals --hours 24

# Simple dashboard
python dashboard.py
```

## ⚠️ **Important Notes**

### **AI Autonomy:**
- **DO NOT** add human constraints
- **DO NOT** limit position sizes
- **DO NOT** restrict stock selection
- **DO NOT** add risk tolerance limits
- **Let AI decide everything**

### **Safety:**
- **Paper Trading Only**: Default uses Alpaca paper trading
- **API Keys**: Never commit to git (excluded by .gitignore)
- **Database**: All data saved to `data/performance.db`
- **Logs**: All activity logged to `logs/` directory

### **Troubleshooting:**
- **Virtual Environment**: Always activate with `source venv/bin/activate`
- **API Keys**: Must be configured in `.env` file
- **Dependencies**: Run `pip install -r requirements.txt` if issues
- **Permissions**: Run `chmod +x *.sh` if scripts not executable

## 🎉 **Success Indicators**

**Setup is successful when:**
- ✅ `python test_api_keys.py` shows all tests passed
- ✅ Individual model tests generate trading signals
- ✅ Live monitoring shows real-time data
- ✅ Performance reports generate successfully
- ✅ Tomorrow setup script runs without errors

## 🚀 **Ready for Autonomous AI Trading!**

**Your AI trading bot has complete autonomy to:**
- Choose any stocks to trade
- Decide position sizes and risk
- Pick trading strategies
- Make unlimited trades
- Use any timeframe

**🤖 AI makes ALL trading decisions using the latest frontier models!** 📈

## 📞 **Support**

If you encounter issues:
1. Check API keys are correctly configured
2. Ensure virtual environment is activated
3. Run `python test_api_keys.py` to diagnose
4. Check logs in `logs/` directory
5. Verify all dependencies installed

**🎯 Your autonomous AI trading bot is ready for tomorrow's trading session!**
