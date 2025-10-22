#!/bin/bash

# 🚀 AI Trading Bot - Tomorrow Morning Setup (Frontier Models)
# This script prepares and starts your autonomous AI trading bot for tomorrow's trading session

echo "🤖 AI-Powered Autonomous Trading Bot"
echo "🚀 Tomorrow Morning Setup (Frontier Models)"
echo "=========================================="

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Please run setup first."
    echo "   Run: python -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Check if .env file exists and has required keys
echo "🔍 Checking configuration..."
if [ ! -f ".env" ]; then
    echo "❌ .env file not found. Please configure your API keys first."
    echo "   Run: cp config/env_template.txt .env"
    echo "   Then edit .env with your API keys"
    exit 1
fi

# Check for required API keys
if ! grep -q "OPENROUTER_API_KEY=your_openrouter_api_key_here" .env; then
    echo "✅ OpenRouter API key configured"
else
    echo "❌ Please configure your OpenRouter API key in .env file"
    exit 1
fi

if ! grep -q "ALPACA_API_KEY=your_alpaca_api_key_here" .env; then
    echo "✅ Alpaca API key configured"
else
    echo "❌ Please configure your Alpaca API key in .env file"
    exit 1
fi

# Run quick test
echo "🧪 Running quick system test..."
python test_api_keys.py

if [ $? -eq 0 ]; then
    echo "✅ System test passed!"
else
    echo "❌ System test failed. Please check your configuration."
    exit 1
fi

# Display available models
echo ""
echo "🚀 Available Frontier AI Models:"
echo "1. Grok_4_Fast_Bot (Elon's latest AI)"
echo "2. Claude_Sonnet_4_5_Bot (Latest Claude)"
echo "3. GPT5_Pro_Bot (Cutting-edge OpenAI)"
echo "4. Gemini_2_5_Flash_Bot (Ultra-fast Google)"
echo "5. DeepSeek_Chat_V3_Bot (Mathematical precision)"
echo "6. Qwen3_Max_Bot (Alibaba's flagship)"
echo "7. Mistral_Large_Bot (Efficient reasoning)"
echo ""

# Start trading session
echo "🎯 Starting autonomous trading session..."
echo "Choose your session type:"
echo "1) Market Analysis (analyze stocks, generate signals)"
echo "2) Trading Session (execute trades)"
echo "3) Full Session (analysis + trading)"
echo "4) Test Individual Model"
echo "5) Test Multiple Models"

read -p "Enter choice (1-5): " choice

case $choice in
    1)
        echo "📊 Starting Market Analysis Session..."
        python main.py --mode manual --session market_analysis
        ;;
    2)
        echo "💰 Starting Trading Session..."
        python main.py --mode manual --session trading_session
        ;;
    3)
        echo "🎯 Starting Full Session..."
        python main.py --mode manual --session full
        ;;
    4)
        echo "🧠 Testing Individual Model..."
        echo "Available models:"
        echo "1) Grok_4_Fast_Bot"
        echo "2) Claude_Sonnet_4_5_Bot"
        echo "3) GPT5_Pro_Bot"
        echo "4) Gemini_2_5_Flash_Bot"
        echo "5) DeepSeek_Chat_V3_Bot"
        echo "6) Qwen3_Max_Bot"
        echo "7) Mistral_Large_Bot"
        read -p "Enter model number (1-7): " model_choice
        
        case $model_choice in
            1) model="Grok_4_Fast_Bot" ;;
            2) model="Claude_Sonnet_4_5_Bot" ;;
            3) model="GPT5_Pro_Bot" ;;
            4) model="Gemini_2_5_Flash_Bot" ;;
            5) model="DeepSeek_Chat_V3_Bot" ;;
            6) model="Qwen3_Max_Bot" ;;
            7) model="Mistral_Large_Bot" ;;
            *) model="Grok_4_Fast_Bot" ;;
        esac
        
        echo "🧠 Testing $model..."
        python main.py --mode manual --session market_analysis --bots $model
        ;;
    5)
        echo "🚀 Testing Multiple Models..."
        echo "Testing top 3 frontier models..."
        python main.py --mode manual --session market_analysis --bots Grok_4_Fast_Bot DeepSeek_Chat_V3_Bot Mistral_Large_Bot
        ;;
    *)
        echo "❌ Invalid choice. Starting Market Analysis..."
        python main.py --mode manual --session market_analysis
        ;;
esac

echo ""
echo "✅ Trading session completed!"
echo "📈 Check the logs for detailed results."
echo ""
echo "🎯 Your autonomous AI trading bot is ready for tomorrow!"
echo "🤖 AI has complete freedom to make all trading decisions."
echo "🚀 Powered by the latest frontier models."