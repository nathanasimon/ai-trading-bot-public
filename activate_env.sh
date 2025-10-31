#!/bin/bash
# Trading Bot Environment Activation Script

echo "🚀 Activating Trading Bot Environment..."
echo "========================================"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Creating one..."
    python3 -m venv venv
    echo "✅ Virtual environment created!"
fi

# Activate virtual environment
source venv/bin/activate

echo "✅ Virtual environment activated!"
echo "📦 Python: $(which python)"
echo "📦 Pip: $(which pip)"
echo ""
echo "🎯 Ready to trade! Run: python main.py"
echo "📝 To deactivate: deactivate"
echo ""


