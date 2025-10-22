# Trading Bot API Setup Guide

This guide will help you set up all the necessary APIs for your AI-powered trading bot.

## Quick Start

### Option 1: Automated Setup (Recommended)

Run the setup script to get started:

```bash
./setup.sh
```

This will:
- Create a virtual environment
- Install all dependencies
- Create your `.env` file
- Set up the project structure

### Option 2: Manual Setup

1. Create virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create environment file:
```bash
cp config/env_template.txt .env
# Edit .env with your API keys
```

### Activate Environment

To activate the virtual environment for future sessions:

```bash
source activate_env.sh
# or manually:
source venv/bin/activate
```

## Required APIs

### 1. Alpaca Trading API (Required)

**Purpose**: Execute trades and get market data

**Setup Steps**:
1. Go to [Alpaca Markets](https://alpaca.markets/)
2. Create a free account
3. Go to "Paper Trading" section (recommended for testing)
4. Generate API keys:
   - API Key ID
   - Secret Key
5. Add these to your `.env` file:
   ```
   ALPACA_API_KEY=your_api_key_here
   ALPACA_SECRET_KEY=your_secret_key_here
   ALPACA_BASE_URL=https://paper-api.alpaca.markets
   ```

**Note**: Start with paper trading to test your bot safely!

### 2. OpenAI API (Optional but Recommended)

**Purpose**: AI-powered trading decisions using GPT models

**Setup Steps**:
1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Create an account
3. Go to "API Keys" section
4. Create a new API key
5. Add to your `.env` file:
   ```
   OPENAI_API_KEY=your_openai_key_here
   ```

**Cost**: Pay-per-use, typically $0.01-0.10 per trading decision

### 3. Anthropic API (Optional but Recommended)

**Purpose**: AI-powered trading decisions using Claude models

**Setup Steps**:
1. Go to [Anthropic Console](https://console.anthropic.com/)
2. Create an account
3. Go to "API Keys" section
4. Create a new API key
5. Add to your `.env` file:
   ```
   ANTHROPIC_API_KEY=your_anthropic_key_here
   ```

**Cost**: Pay-per-use, typically $0.01-0.10 per trading decision

## Installation

### Using Virtual Environment (Recommended)

1. **Create and activate virtual environment:**
```bash
python3 -m venv venv
source venv/bin/activate
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Create environment file:**
```bash
cp config/env_template.txt .env
```

4. **Edit `.env` with your actual API keys**

### Without Virtual Environment

```bash
pip3 install -r requirements.txt
cp config/env_template.txt .env
# Edit .env with your API keys
```

**Note:** Always use a virtual environment to avoid conflicts with system packages!

## Configuration Options

### Trading Parameters

```bash
# Initial capital for trading
INITIAL_CAPITAL=1000

# Maximum position size (10% of portfolio)
MAX_POSITION_SIZE=0.1

# Risk tolerance (5% max loss per trade)
RISK_TOLERANCE=0.05

# Target stocks to trade
TARGET_STOCKS=TSMC,ASML,JNJ
```

### Trading Schedule

```bash
# Minutes before market close to trade
PRE_CLOSE_MINUTES=30

# Minutes after market open to trade
POST_OPEN_MINUTES=30
```

## Testing Your Setup

### 1. Test Configuration

```bash
python -c "from config.settings import TradingConfig; print(TradingConfig.from_env())"
```

### 2. Test Data Collection

```bash
python -c "
import asyncio
from utils.data_collector import DataCollector

async def test():
    async with DataCollector() as collector:
        data = await collector.get_stock_price('AAPL')
        print('Stock data:', data)

asyncio.run(test())
"
```

### 3. Test AI Decision Engine

```bash
python -c "
import asyncio
from utils.ai_decision_engine import AIDecisionEngine

async def test():
    engine = AIDecisionEngine()
    decisions = await engine.analyze_and_decide('AAPL')
    print('AI decisions:', decisions)

asyncio.run(test())
"
```

## Running the Bot

### 1. Paper Trading (Recommended First)

```bash
python main.py
```

### 2. Live Trading (After Testing)

1. Change `ALPACA_BASE_URL` to `https://api.alpaca.markets`
2. Ensure you have sufficient funds in your Alpaca account
3. Start with small position sizes
4. Monitor closely

## Troubleshooting

### Common Issues

1. **API Key Errors**
   - Verify keys are correct in `.env` file
   - Check for extra spaces or quotes
   - Ensure keys have proper permissions

2. **Import Errors**
   - Run `pip install -r requirements.txt`
   - Check Python version (3.8+ required)

3. **Data Collection Issues**
   - Check internet connection
   - Verify stock symbols are valid
   - Some data sources may have rate limits

4. **AI API Errors**
   - Check API key validity
   - Verify account has sufficient credits
   - Check rate limits

### Getting Help

- Check logs in `logs/trading_bot.log`
- Review error messages in console output
- Test individual components separately

## Security Notes

- Never commit your `.env` file to version control
- Use paper trading for testing
- Start with small amounts for live trading
- Monitor your bot's performance regularly
- Set up proper risk management

## Next Steps

1. Run the setup script
2. Configure your API keys
3. Test with paper trading
4. Monitor performance
5. Gradually increase position sizes
6. Consider live trading when confident

Good luck with your trading bot! 🤖📈
