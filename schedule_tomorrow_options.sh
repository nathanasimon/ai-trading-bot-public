#!/bin/bash

# 🎯 Options Pre-Generation for Tomorrow Morning
# Run this tonight to generate and schedule options trades for tomorrow

echo "🎯 Options Pre-Generation & Scheduling"
echo "======================================"
echo ""
echo "This will:"
echo "1. Pre-generate options trades for tomorrow"
echo "2. Schedule execution at 9:30 AM tomorrow"
echo "3. Let you sleep while AI handles everything"
echo ""

# Activate environment
source venv/bin/activate

# Run the options scheduler
echo "🚀 Starting options pre-generation..."
python options_scheduler.py
