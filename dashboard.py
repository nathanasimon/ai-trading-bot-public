#!/usr/bin/env python3
"""
Simple dashboard for AI trading bot performance.
"""

import asyncio
import sys
from pathlib import Path
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from utils.live_monitor import PerformanceTracker, PerformanceAnalyzer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text

console = Console()


def display_performance_summary():
    """Display performance summary."""
    try:
        tracker = PerformanceTracker()
        analyzer = PerformanceAnalyzer(tracker)
        
        # Get latest performance
        performance = tracker.get_latest_performance()
        
        if not performance:
            console.print("❌ No performance data available")
            return
        
        # Create performance table
        table = Table(title="🤖 AI Trading Bot Performance Summary")
        table.add_column("Bot Name", style="cyan")
        table.add_column("AI Model", style="magenta")
        table.add_column("Signals", justify="right", style="green")
        table.add_column("Trades", justify="right", style="blue")
        table.add_column("Return %", justify="right", style="yellow")
        table.add_column("Win Rate", justify="right", style="red")
        table.add_column("Status", style="white")
        
        for data in performance:
            status = "🟢 Active" if data.get('total_signals', 0) > 0 else "🔴 Inactive"
            table.add_row(
                data.get('bot_name', 'Unknown'),
                data.get('ai_model', 'N/A'),
                str(data.get('total_signals', 0)),
                str(data.get('total_trades', 0)),
                f"{data.get('return_percentage', 0):.2f}%",
                f"{data.get('win_rate', 0):.1%}",
                status
            )
        
        console.print(table)
        
        # Show recent signals
        signals = tracker.get_trading_signals(hours=24)
        if signals:
            console.print(f"\n📊 Recent Signals (Last 24h): {len(signals)}")
            
            signals_table = Table(title="Recent Trading Signals")
            signals_table.add_column("Time", style="cyan")
            signals_table.add_column("Bot", style="magenta")
            signals_table.add_column("Symbol", style="green")
            signals_table.add_column("Action", style="yellow")
            signals_table.add_column("Strike", justify="right", style="blue")
            signals_table.add_column("Confidence", justify="right", style="red")
            
            for signal in signals[:10]:  # Show last 10
                signals_table.add_row(
                    signal.get('timestamp', '')[:16],
                    signal.get('bot_name', ''),
                    signal.get('symbol', ''),
                    signal.get('action', ''),
                    f"${signal.get('strike_price', 0):.2f}",
                    f"{signal.get('confidence', 0):.2f}"
                )
            
            console.print(signals_table)
        
    except Exception as e:
        console.print(f"❌ Error displaying performance: {e}")


def display_live_status():
    """Display live status."""
    try:
        tracker = PerformanceTracker()
        
        # Get latest data
        performance = tracker.get_latest_performance()
        signals = tracker.get_trading_signals(hours=1)  # Last hour
        
        # Create status panel
        content = Text()
        content.append("🚀 AI Trading Bot Live Status\n", style="bold blue")
        content.append(f"Last Update: {datetime.now().strftime('%H:%M:%S')}\n")
        content.append(f"Active Bots: {len(performance)}\n")
        content.append(f"Signals (1h): {len(signals)}\n")
        
        if performance:
            total_signals = sum(d.get('total_signals', 0) for d in performance)
            total_trades = sum(d.get('total_trades', 0) for d in performance)
            content.append(f"Total Signals: {total_signals}\n")
            content.append(f"Total Trades: {total_trades}\n")
        
        panel = Panel(content, title="Live Status", border_style="green")
        console.print(panel)
        
    except Exception as e:
        console.print(f"❌ Error displaying live status: {e}")


def export_data():
    """Export performance data."""
    try:
        tracker = PerformanceTracker()
        analyzer = PerformanceAnalyzer(tracker)
        
        filename = analyzer.export_performance_data()
        console.print(f"✅ Performance data exported to: {filename}")
        
    except Exception as e:
        console.print(f"❌ Error exporting data: {e}")


def main():
    """Main dashboard."""
    console.print("🤖 AI Trading Bot Dashboard", style="bold blue")
    console.print("=" * 50)
    
    while True:
        console.print("\nChoose an option:")
        console.print("1. Performance Summary")
        console.print("2. Live Status")
        console.print("3. Export Data")
        console.print("4. Exit")
        
        choice = input("\nEnter choice (1-4): ").strip()
        
        if choice == "1":
            display_performance_summary()
        elif choice == "2":
            display_live_status()
        elif choice == "3":
            export_data()
        elif choice == "4":
            console.print("👋 Goodbye!")
            break
        else:
            console.print("❌ Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
