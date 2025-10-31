y
### Main Trading
```bash
# Main application (manual or scheduler mode)
python main.py --mode manual --session market_analysis
python main.py --mode manual --session trading_session
python main.py --mode scheduler

# Execute trades
python execute_trades_now.py          # Execute trades immediately
python execute_stock_trades.py        # Execute stock trades
python execute_real_options.py        # Execute options trades
python execute_scheduled_trades.py    # Execute pre-scheduled trades
```

### Options Trading
```bash
# Analyze options chains
python analyze_options_chain.py

# Schedule options for tomorrow
python options_scheduler.py
./schedule_tomorrow_options.sh
```

### Performance Tracking
```bash
# Live monitoring
python live_monitor.py --mode monitor
python live_monitor.py --mode report
python live_monitor.py --mode signals --hours 24

# Performance tracking
python short_term_tracker.py
python simple_tracker.py

# Performance testing
python ai_options_performance_test.py
```

### Setup & Testing
```bash
# Setup
python setup_apis.py
python setup_for_tomorrow.py
./setup.sh

# Testing
python test_api_keys.py
python test_setup.py
```

## 📊 Live Monitoring

```bash
# Real-time dashboard
python live_monitor.py --mode monitor

# Performance reports
python live_monitor.py --mode report

# Signal history
python live_monitor.py --mode signals --hours 24
```

## 📁 Project Structure

```
TradingBot/
├── bots/                           # Trading bot implementations
│   ├── base_bot.py                # Base bot class
│   └── earnings_bot.py            # Earnings-focused bot
├── config/                         # Configuration files
│   ├── bot_configs.yaml           # Bot configurations
│   ├── config_loader.py           # Config loader
│   ├── settings.py                # Settings management
│   └── env_template.txt           # Environment template
├── utils/                          # Utility modules
│   ├── ai_decision_engine.py      # AI decision logic
│   ├── data_collector.py          # Market data collection
│   ├── scheduler.py               # Trading scheduler
│   ├── monitoring.py              # Monitoring utilities
│   └── live_monitor.py            # Headless live monitoring
├── data/                           # Data storage
│   ├── performance.db             # SQLite performance database
│   ├── scheduled_trades.json      # Pre-scheduled trades
│   └── *.json                     # Performance exports
├── logs/                           # Trading logs
│   ├── trading_bot.log            # Main log
│   ├── real_options_execution.log # Options execution log
│   ├── ai_options_performance.log # AI performance log
│   └── options_chain_analysis.log # Options analysis log
├── main.py                         # Main application entry point
├── execute_real_options.py         # Options trade executor
├── execute_scheduled_trades.py     # Scheduled trade executor
├── execute_stock_trades.py         # Stock trade executor
├── execute_trades_now.py           # Immediate trade executor
├── analyze_options_chain.py        # Options chain analyzer
├── options_scheduler.py            # Options scheduling system
├── live_monitor.py                 # Live monitoring dashboard
├── short_term_tracker.py           # Short-term trade tracking
├── simple_tracker.py               # Simple trade tracking
├── dashboard.py                    # Simple dashboard
├── test_api_keys.py                # API testing
├── setup_for_tomorrow.py           # Tomorrow setup
└── start_trading_tomorrow.sh       # Quick start script
```

## ⚠️ Important

- **Paper Trading Only**: Safe testing environment via Alpaca paper trading
- **API Keys Required**: Alpaca (trading) + OpenRouter (AI models)
- **AI Autonomy**: Don't add human constraints - AI makes all decisions
- **Live Tracking**: All data saved to SQLite database and JSON exports
- **Risk Warning**: Even in paper trading, monitor AI decisions closely

## 🎯 Trading Strategies Supported

The AI can autonomously choose from:
- **Momentum Trading**: Following price trends
- **Scalping**: High-frequency, low-cost entries
- **Volatility Straddles**: ATM call/put combinations
- **Value Investing**: Finding undervalued stocks
- **Growth Investing**: Investing in growing companies
- **Technical Analysis**: Using charts and indicators
- **Fundamental Analysis**: Analyzing company fundamentals
- **Options Strategies**: Calls, puts, spreads, straddles

## 📈 Performance Metrics Tracked

- Portfolio value and returns
- Total trades executed
- Success rate
- Profit/loss per trade
- Trading frequency
- Strategy performance
- Model performance comparison

## 🔐 Security & Best Practices

- **API Keys**: Stored in `.env` file (never committed)
- **Paper Trading**: Always test with paper trading first
- **Logging**: Comprehensive logging for debugging and auditing
- **Error Handling**: Robust error handling throughout

## 📚 Documentation

See `PROJECT_DOCUMENTATION.md` for complete technical documentation including:
- System architecture
- API integration details
- Troubleshooting guides
- Engineering challenges and solutions

## 🎉 Ready for Autonomous AI Trading!

**Your AI trading bot has complete autonomy to make all trading decisions using the latest frontier models!** The system supports both stock and options trading with comprehensive performance tracking and monitoring. 🤖📈

**Status**: ✅ Fully Operational | **Last Updated**: October 22, 2025
