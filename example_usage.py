"""
Example usage script for the trading bot system.
"""

import asyncio
from config.settings import TradingConfig, BotConfig
from bots.earnings_bot import EarningsTradingBot
from utils.scheduler import TradingScheduler


async def example_manual_trading():
    """Example of running a manual trading session."""
    print("🤖 Running Manual Trading Session Example")
    
    # Create configuration
    config = TradingConfig(
        alpaca_api_key="your_api_key_here",
        alpaca_secret_key="your_secret_key_here",
        initial_capital=1000.0,
        target_stocks=["TSMC", "ASML", "JNJ"]
    )
    
    # Create bot configuration
    bot_config = BotConfig(
        bot_name="ExampleBot",
        ai_model="claude-3-sonnet-20240229",
        strategy="earnings_momentum",
        max_trades_per_day=3,
        min_confidence_threshold=0.7
    )
    
    # Create bot
    bot = EarningsTradingBot(config, bot_config)
    
    print(f"Created bot: {bot_config.bot_name}")
    print(f"Initial capital: ${config.initial_capital}")
    print(f"Target stocks: {config.target_stocks}")
    
    # Run pre-earnings analysis for TSMC
    print("\n📊 Running earnings analysis for TSMC...")
    analysis = await bot.run_earnings_analysis("TSMC")
    
    if analysis:
        print(f"Analysis completed for {analysis['symbol']}")
        print(f"Earnings data: {analysis.get('earnings_data', {})}")
        print(f"Options analysis: {analysis.get('options_analysis', {})}")
    
    # Run trading session
    print("\n🎯 Running trading session...")
    results = await bot.run_trading_session()
    
    print(f"Trading session completed. Generated {len(results)} trade results.")
    
    # Display performance
    performance = bot.get_performance_summary()
    print(f"\n📈 Performance Summary:")
    print(f"Portfolio Value: ${performance['portfolio_value']:.2f}")
    print(f"Total Return: {performance['return_pct']:.2f}%")
    print(f"Total Trades: {performance['total_trades']}")
    print(f"Success Rate: {performance['success_rate']:.2f}")


async def example_scheduler_usage():
    """Example of using the scheduler."""
    print("⏰ Running Scheduler Example")
    
    # Create configuration
    config = TradingConfig(
        alpaca_api_key="your_api_key_here",
        alpaca_secret_key="your_secret_key_here"
    )
    
    # Create multiple bot configurations
    bot_configs = [
        BotConfig(
            bot_name="ClaudeBot",
            ai_model="claude-3-sonnet-20240229",
            strategy="earnings_momentum"
        ),
        BotConfig(
            bot_name="GPTBot",
            ai_model="gpt-4",
            strategy="earnings_volatility"
        )
    ]
    
    # Create scheduler
    scheduler = TradingScheduler(config, bot_configs)
    
    print(f"Created scheduler with {len(bot_configs)} bots")
    
    # Run manual session
    print("\n🎯 Running manual pre-earnings session...")
    results = await scheduler.run_manual_session("pre_earnings")
    
    for bot_name, signals in results.items():
        print(f"{bot_name}: {len(signals)} signals generated")
    
    # Get performance comparison
    performance = scheduler.get_all_performance()
    print(f"\n📊 Performance Comparison:")
    
    for bot_name, perf in performance.items():
        print(f"{bot_name}: ${perf.get('portfolio_value', 0):.2f} "
              f"({perf.get('return_pct', 0):.2f}% return)")


async def example_data_collection():
    """Example of data collection."""
    print("📊 Running Data Collection Example")
    
    from utils.data_collector import DataCollector
    
    async with DataCollector() as collector:
        # Get stock data
        print("Getting TSMC stock data...")
        stock_data = await collector.get_stock_price("TSMC")
        print(f"TSMC Price: ${stock_data.get('current_price', 0):.2f}")
        
        # Get earnings data
        print("Getting earnings data...")
        earnings_data = await collector.get_earnings_data("TSMC")
        print(f"Next Earnings: {earnings_data.get('next_earnings_date', 'Unknown')}")
        
        # Get options chain
        print("Getting options chain...")
        options_chain = await collector.get_options_chain("TSMC")
        print(f"Options chain: {len(options_chain)} options")
        
        # Get news
        print("Getting recent news...")
        news = await collector.get_news_data("TSMC", limit=3)
        print(f"Recent news: {len(news)} articles")
        
        for article in news:
            print(f"  - {article['title'][:50]}...")


if __name__ == "__main__":
    print("🚀 AI-Powered Options Trading Bot Examples")
    print("=" * 50)
    
    # Run examples
    asyncio.run(example_data_collection())
    print("\n" + "=" * 50)
    
    asyncio.run(example_manual_trading())
    print("\n" + "=" * 50)
    
    asyncio.run(example_scheduler_usage())
    
    print("\n✅ Examples completed!")
    print("\nTo run the full system:")
    print("1. Set up your API keys in .env file")
    print("2. Run: python main.py --mode manual --session pre_earnings")
    print("3. Or run: python main.py --mode scheduler")




