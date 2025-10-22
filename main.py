"""
Main application for the trading bot system.
"""

import asyncio
import argparse
import sys
from typing import List

from loguru import logger
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from config.settings import TradingConfig, BotConfig
from utils.scheduler import TradingScheduler


def create_example_bot_configs() -> List[BotConfig]:
    """Create example bot configurations using OpenRouter frontier models."""
    return [
        # Latest Frontier Models
        BotConfig(
            bot_name="Claude_Sonnet_4_5_Bot",
            ai_model="anthropic/claude-sonnet-4.5",
            strategy="advanced_reasoning"
        ),
        BotConfig(
            bot_name="GPT5_Pro_Bot",
            ai_model="openai/gpt-5-pro",
            strategy="cutting_edge_analysis"
        ),
        BotConfig(
            bot_name="Gemini_2_5_Flash_Bot",
            ai_model="google/gemini-2.5-flash",
            strategy="ultra_fast_trading"
        ),
        BotConfig(
            bot_name="Grok_4_Fast_Bot",
            ai_model="x-ai/grok-4-fast",
            strategy="real_time_decisions"
        ),
        BotConfig(
            bot_name="DeepSeek_Chat_V3_Bot",
            ai_model="deepseek/deepseek-chat-v3-0324",
            strategy="mathematical_precision"
        ),
        BotConfig(
            bot_name="Qwen3_Max_Bot",
            ai_model="qwen/qwen3-max",
            strategy="comprehensive_analysis"
        ),
        
        # Reliable Legacy Models
        BotConfig(
            bot_name="Mistral_Large_Bot",
            ai_model="mistralai/mistral-large",
            strategy="efficient_reasoning"
        )
    ]


def display_performance_table(performance_data: dict):
    """Display performance data in a nice table."""
    console = Console()
    
    table = Table(title="Trading Bot Performance Summary")
    table.add_column("Bot Name", style="cyan")
    table.add_column("AI Model", style="magenta")
    table.add_column("Portfolio Value", style="green")
    table.add_column("Return %", style="green")
    table.add_column("Total Trades", style="blue")
    table.add_column("Success Rate", style="blue")
    
    for bot_name, data in performance_data.items():
        table.add_row(
            bot_name,
            data.get('bot_config', {}).get('ai_model', 'N/A'),
            f"${data.get('portfolio_value', 0):.2f}",
            f"{data.get('return_pct', 0):.2f}%",
            str(data.get('total_trades', 0)),
            f"{data.get('success_rate', 0):.2f}"
        )
    
    console.print(table)


async def run_manual_session(scheduler: TradingScheduler, session_type: str):
    """Run a manual trading session."""
    console = Console()
    
    console.print(Panel(f"Running Manual {session_type.title()} Session", style="bold blue"))
    
    results = await scheduler.run_manual_session(session_type)
    
    for bot_name, signals in results.items():
        console.print(f"\n[bold]{bot_name}[/bold]:")
        if signals:
            for signal in signals:
                console.print(f"  - {signal.symbol} {signal.trade_type.value} "
                            f"strike ${signal.strike_price} "
                            f"confidence: {signal.confidence:.2f}")
        else:
            console.print("  No signals generated")


async def main():
    """Main application entry point."""
    parser = argparse.ArgumentParser(description="AI-Powered Options Trading Bot")
    parser.add_argument("--mode", choices=["scheduler", "manual"], default="manual",
                       help="Run mode: scheduler for continuous operation, manual for one-time runs")
    parser.add_argument("--session", choices=["market_analysis", "trading_session", "full"],
                       default="market_analysis", help="Type of session to run")
    parser.add_argument("--config", help="Path to configuration file")
    parser.add_argument("--bots", nargs="+", help="Specific bots to run")
    
    args = parser.parse_args()
    
    # Load configuration
    try:
        config = TradingConfig.from_env()
        logger.info("Configuration loaded successfully")
    except Exception as e:
        logger.error(f"Failed to load configuration: {e}")
        sys.exit(1)
    
    # Create bot configurations
    bot_configs = create_example_bot_configs()
    
    # Filter bots if specified
    if args.bots:
        bot_configs = [bc for bc in bot_configs if bc.bot_name in args.bots]
    
    if not bot_configs:
        logger.error("No valid bot configurations found")
        sys.exit(1)
    
    # Create scheduler
    scheduler = TradingScheduler(config, bot_configs)
    
    console = Console()
    console.print(Panel("AI-Powered Autonomous Trading Bot System", style="bold green"))
    console.print(f"Initial Capital: ${config.initial_capital}")
    console.print(f"Active Bots: {len(bot_configs)}")
    console.print("🤖 AI has complete freedom to choose stocks and trading strategies")
    
    if args.mode == "scheduler":
        console.print("\n[bold yellow]Starting Scheduler Mode[/bold yellow]")
        console.print("Press Ctrl+C to stop")
        
        try:
            scheduler.start()
            
            # Keep running until interrupted
            while True:
                await asyncio.sleep(60)
                
                # Display periodic updates
                if scheduler.is_market_hours():
                    performance = scheduler.get_all_performance()
                    display_performance_table(performance)
                
        except KeyboardInterrupt:
            console.print("\n[bold red]Stopping scheduler...[/bold red]")
            scheduler.stop()
    
    elif args.mode == "manual":
        console.print(f"\n[bold yellow]Running Manual {args.session.title()} Session[/bold yellow]")
        
        # Run manual session
        await run_manual_session(scheduler, args.session)
        
        # Display performance
        performance = scheduler.get_all_performance()
        display_performance_table(performance)
        
        console.print("\n[bold green]Manual session completed![/bold green]")


if __name__ == "__main__":
    asyncio.run(main())



