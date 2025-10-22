#!/usr/bin/env python3
"""
Live monitoring script for AI trading bot performance.
Run this to track real-time performance and data.
"""

import asyncio
import argparse
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config.settings import TradingConfig
from utils.scheduler import TradingScheduler
from utils.live_monitor import LiveMonitor, PerformanceTracker, PerformanceAnalyzer
from main import create_example_bot_configs
from loguru import logger


async def start_live_monitoring(refresh_interval: int = 5):
    """Start live monitoring dashboard."""
    try:
        # Load configuration
        config = TradingConfig.from_env()
        bot_configs = create_example_bot_configs()
        
        # Initialize components
        scheduler = TradingScheduler(config, bot_configs)
        tracker = PerformanceTracker()
        monitor = LiveMonitor(scheduler, tracker)
        
        logger.info("Starting live monitoring dashboard...")
        logger.info(f"Refresh interval: {refresh_interval} seconds")
        logger.info("Press Ctrl+C to stop monitoring")
        
        # Start live monitoring
        await monitor.start_live_monitoring(refresh_interval)
        
    except KeyboardInterrupt:
        logger.info("Live monitoring stopped by user")
    except Exception as e:
        logger.error(f"Error in live monitoring: {e}")


async def generate_performance_report():
    """Generate and display performance report."""
    try:
        tracker = PerformanceTracker()
        analyzer = PerformanceAnalyzer(tracker)
        
        logger.info("Generating performance report...")
        
        # Generate daily report
        report = analyzer.generate_daily_report()
        
        print("\n" + "="*60)
        print("📊 DAILY PERFORMANCE REPORT")
        print("="*60)
        print(f"Date: {report['date']}")
        print(f"Total Bots: {report['total_bots']}")
        print(f"Total Signals: {report['total_signals']}")
        print(f"Total Trades: {report['total_trades']}")
        print(f"Average Return: {report['avg_return']:.2f}%")
        
        if report['top_performer']:
            print(f"Top Performer: {report['top_performer']['bot_name']} ({report['top_performer']['return_percentage']:.2f}%)")
        
        print("\n📈 Signal Breakdown:")
        for action, count in report['signals_breakdown'].items():
            print(f"  {action}: {count}")
        
        # Export data
        filename = analyzer.export_performance_data()
        print(f"\n💾 Data exported to: {filename}")
        
    except Exception as e:
        logger.error(f"Error generating report: {e}")


async def show_latest_signals(hours: int = 24):
    """Show latest trading signals."""
    try:
        tracker = PerformanceTracker()
        signals = tracker.get_trading_signals(hours=hours)
        
        print(f"\n📊 Latest Trading Signals (Last {hours} hours)")
        print("="*80)
        
        if not signals:
            print("No signals found in the specified time period.")
            return
        
        for signal in signals[:20]:  # Show last 20 signals
            executed = "✅" if signal.get('executed') else "⏳"
            print(f"{signal.get('timestamp', '')[:16]} | "
                  f"{signal.get('bot_name', ''):<20} | "
                  f"{signal.get('symbol', ''):<6} | "
                  f"{signal.get('action', ''):<12} | "
                  f"${signal.get('strike_price', 0):<8.2f} | "
                  f"{signal.get('confidence', 0):<6.2f} | "
                  f"{executed}")
        
        print(f"\nTotal signals: {len(signals)}")
        
    except Exception as e:
        logger.error(f"Error showing signals: {e}")


async def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="AI Trading Bot Live Monitor")
    parser.add_argument("--mode", choices=["monitor", "report", "signals"], 
                       default="monitor", help="Mode to run")
    parser.add_argument("--refresh", type=int, default=5, 
                       help="Refresh interval in seconds (monitor mode)")
    parser.add_argument("--hours", type=int, default=24, 
                       help="Hours to look back for signals")
    
    args = parser.parse_args()
    
    if args.mode == "monitor":
        await start_live_monitoring(args.refresh)
    elif args.mode == "report":
        await generate_performance_report()
    elif args.mode == "signals":
        await show_latest_signals(args.hours)


if __name__ == "__main__":
    asyncio.run(main())
