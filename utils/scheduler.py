"""
Trading scheduler to run bots at specific times.
"""

import asyncio
import schedule
import time
from datetime import datetime, timedelta
from typing import Dict, List
import threading

from loguru import logger
from bots.earnings_bot import EarningsTradingBot
from config.settings import TradingConfig, BotConfig


class TradingScheduler:
    """Schedules trading bot execution."""
    
    def __init__(self, config: TradingConfig, bot_configs: List[BotConfig]):
        self.config = config
        self.bot_configs = bot_configs
        self.bots: Dict[str, EarningsTradingBot] = {}
        self.running = False
        self.scheduler_thread = None
        self.performance_tracker = None  # Will be set later to avoid circular import
        
        # Initialize bots
        for bot_config in bot_configs:
            bot = EarningsTradingBot(config, bot_config)
            self.bots[bot_config.bot_name] = bot
    
    def set_performance_tracker(self, tracker):
        """Set performance tracker and inject into bots."""
        self.performance_tracker = tracker
        for bot in self.bots.values():
            bot.performance_tracker = tracker
    
    def start(self):
        """Start the scheduler."""
        logger.info("Starting trading scheduler")
        
        # Schedule pre-market trading (30 minutes after open)
        schedule.every().day.at("09:30").do(self._run_pre_market_trading)
        
        # Schedule pre-close trading (30 minutes before close)
        schedule.every().day.at("15:30").do(self._run_pre_close_trading)
        
        # Schedule daily performance report
        schedule.every().day.at("16:30").do(self._run_daily_report)
        
        self.running = True
        self.scheduler_thread = threading.Thread(target=self._run_scheduler)
        self.scheduler_thread.daemon = True
        self.scheduler_thread.start()
        
        logger.info("Trading scheduler started")
    
    def stop(self):
        """Stop the scheduler."""
        logger.info("Stopping trading scheduler")
        self.running = False
        schedule.clear()
        
        if self.scheduler_thread:
            self.scheduler_thread.join(timeout=5)
        
        logger.info("Trading scheduler stopped")
    
    def _run_scheduler(self):
        """Run the scheduler loop."""
        while self.running:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    
    async def _run_pre_market_trading(self):
        """Run pre-market trading session."""
        logger.info("Starting pre-market trading session")
        
        tasks = []
        for bot_name, bot in self.bots.items():
            task = asyncio.create_task(bot.run_pre_earnings_session())
            tasks.append(task)
        
        if tasks:
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for i, result in enumerate(results):
                bot_name = list(self.bots.keys())[i]
                if isinstance(result, Exception):
                    logger.error(f"Error in pre-market trading for {bot_name}: {result}")
                else:
                    logger.info(f"Pre-market session completed for {bot_name}: {len(result)} signals")
    
    async def _run_pre_close_trading(self):
        """Run pre-close trading session."""
        logger.info("Starting pre-close trading session")
        
        tasks = []
        for bot_name, bot in self.bots.items():
            task = asyncio.create_task(bot.run_post_earnings_session())
            tasks.append(task)
        
        if tasks:
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for i, result in enumerate(results):
                bot_name = list(self.bots.keys())[i]
                if isinstance(result, Exception):
                    logger.error(f"Error in pre-close trading for {bot_name}: {result}")
                else:
                    logger.info(f"Pre-close session completed for {bot_name}: {len(result)} signals")
    
    async def _run_daily_report(self):
        """Run daily performance report."""
        logger.info("Generating daily performance report")
        
        for bot_name, bot in self.bots.items():
            try:
                summary = bot.get_bot_summary()
                logger.info(f"Daily Report - {bot_name}:")
                logger.info(f"  Portfolio Value: ${summary['portfolio_value']:.2f}")
                logger.info(f"  Total Return: {summary['return_pct']:.2f}%")
                logger.info(f"  Total Trades: {summary['total_trades']}")
                logger.info(f"  Success Rate: {summary['success_rate']:.2f}")
                logger.info(f"  Daily Trades: {bot.daily_trades}")
                
            except Exception as e:
                logger.error(f"Error generating report for {bot_name}: {e}")
    
    async def run_manual_session(self, session_type: str = "market_analysis") -> Dict[str, List]:
        """Run a manual trading session."""
        logger.info(f"Running manual {session_type} session")
        
        results = {}
        
        for bot_name, bot in self.bots.items():
            try:
                if session_type == "market_analysis":
                    signals = await bot.run_pre_earnings_session()  # Now general market analysis
                elif session_type == "trading_session":
                    signals = await bot.run_post_earnings_session()  # Now general trading session
                else:
                    signals = await bot.run_trading_session()
                
                results[bot_name] = signals
                logger.info(f"Manual session completed for {bot_name}: {len(signals)} signals")
                
            except Exception as e:
                logger.error(f"Error in manual session for {bot_name}: {e}")
                results[bot_name] = []
        
        return results
    
    def get_all_performance(self) -> Dict[str, Dict]:
        """Get performance summary for all bots."""
        performance = {}
        
        for bot_name, bot in self.bots.items():
            try:
                performance[bot_name] = bot.get_performance_summary()
            except Exception as e:
                logger.error(f"Error getting performance for {bot_name}: {e}")
                performance[bot_name] = {}
        
        return performance
    
    def is_market_hours(self) -> bool:
        """Check if it's currently market hours."""
        now = datetime.now()
        market_open = now.replace(hour=9, minute=30, second=0, microsecond=0)
        market_close = now.replace(hour=16, minute=0, second=0, microsecond=0)
        
        # Check if it's a weekday
        if now.weekday() >= 5:  # Saturday = 5, Sunday = 6
            return False
        
        return market_open <= now <= market_close
    
    def get_next_trading_time(self) -> str:
        """Get the next scheduled trading time."""
        next_run = schedule.next_run()
        if next_run:
            return next_run.strftime("%Y-%m-%d %H:%M:%S")
        return "No scheduled runs"



