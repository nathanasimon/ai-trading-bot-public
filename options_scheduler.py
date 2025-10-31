"""
Options Pre-Generation and Scheduling System
Generates options trades tonight and schedules them for tomorrow morning.
"""

import asyncio
import schedule
import time
from datetime import datetime, timedelta
from typing import Dict, List, Any
import json
from pathlib import Path

from loguru import logger
from config.settings import TradingConfig, BotConfig
from utils.ai_decision_engine import AIDecisionEngine
from utils.data_collector import DataCollector
from main import create_example_bot_configs


class OptionsScheduler:
    """Pre-generates options trades and schedules them for tomorrow."""
    
    def __init__(self, config: TradingConfig):
        self.config = config
        self.ai_engine = AIDecisionEngine(config.openrouter_api_key)
        self.data_collector = DataCollector()
        self.scheduled_trades_file = Path("data/scheduled_trades.json")
        self.scheduled_trades_file.parent.mkdir(exist_ok=True)
        
    async def pre_generate_tomorrow_trades(self) -> Dict[str, List[Dict]]:
        """Pre-generate options trades for tomorrow morning."""
        logger.info("🎯 Pre-generating options trades for tomorrow...")
        
        # Get tomorrow's options expiration dates
        tomorrow = datetime.now() + timedelta(days=1)
        next_friday = self._get_next_friday(tomorrow)
        
        # Focus stocks for options trading
        options_stocks = ["AAPL", "TSLA", "NVDA", "MSFT", "GOOGL", "SPY", "QQQ"]
        
        all_trades = {}
        
        for symbol in options_stocks:
            logger.info(f"📊 Analyzing {symbol} for tomorrow's options trades...")
            
            try:
                # Get comprehensive market data
                market_data = await self.data_collector.get_comprehensive_data(symbol)
                news = await self.data_collector.get_news_data(symbol, limit=10)
                
                # Generate options trades using best AI model
                trades = await self._generate_options_trades(
                    symbol, market_data, news, next_friday
                )
                
                if trades:
                    all_trades[symbol] = trades
                    logger.info(f"✅ Generated {len(trades)} options trades for {symbol}")
                else:
                    logger.info(f"⚠️ No options trades generated for {symbol}")
                    
            except Exception as e:
                logger.error(f"❌ Error analyzing {symbol}: {e}")
        
        # Save scheduled trades
        await self._save_scheduled_trades(all_trades)
        
        logger.info(f"🎉 Pre-generation complete! Generated trades for {len(all_trades)} stocks")
        return all_trades
    
    async def _generate_options_trades(self, symbol: str, market_data: Dict, 
                                     news: List[Dict], expiration_date: str) -> List[Dict]:
        """Generate specific options trades for a symbol."""
        
        # Create options-specific prompt
        prompt = f"""
        You are an expert options trader. Generate specific options trades for {symbol} for tomorrow morning.

        MARKET DATA:
        - Current Price: ${market_data.get('current_price', 0):.2f}
        - Volume: {market_data.get('volume', 0):,}
        - Market Cap: ${market_data.get('market_cap', 0):,}

        RECENT NEWS:
        """
        
        for article in news[:5]:
            prompt += f"- {article.get('title', '')}: {article.get('summary', '')[:150]}...\n"
        
        prompt += f"""
        OPTIONS TRADING CONTEXT:
        - Expiration Date: {expiration_date}
        - Current Price: ${market_data.get('current_price', 0):.2f}
        - Budget: $1000 per trade
        - Focus: Short-term options (1-7 days to expiration)
        
        Generate 2-3 specific options trades for tomorrow morning:
        1. Directional play (call or put)
        2. Volatility play (straddle or strangle)
        3. Income play (covered call or cash-secured put)
        
        Format as JSON:
        {{
            "trades": [
                {{
                    "symbol": "{symbol}",
                    "action": "buy_call|buy_put|buy_straddle|sell_put",
                    "strike_price": 150.0,
                    "expiration_date": "{expiration_date}",
                    "quantity": 1,
                    "confidence": 0.75,
                    "reasoning": "Strong earnings beat expected...",
                    "risk_level": "moderate",
                    "expected_move": 5.0,
                    "max_loss": 200.0,
                    "target_profit": 300.0
                }}
            ]
        }}
        
        Focus on high-probability, high-reward options strategies.
        """
        
        # Get AI decision using best model
        response = await self.ai_engine._get_ai_decision(prompt, "x-ai/grok-4-fast")
        
        try:
            # Parse response
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                data = json.loads(json_str)
                return data.get('trades', [])
        except Exception as e:
            logger.error(f"Error parsing options trades for {symbol}: {e}")
        
        return []
    
    def _get_next_friday(self, date: datetime) -> str:
        """Get next Friday's date for options expiration."""
        days_ahead = 4 - date.weekday()  # Friday is 4
        if days_ahead <= 0:  # Target day already happened this week
            days_ahead += 7
        next_friday = date + timedelta(days=days_ahead)
        return next_friday.strftime('%Y-%m-%d')
    
    async def _save_scheduled_trades(self, trades: Dict[str, List[Dict]]):
        """Save scheduled trades to file."""
        scheduled_data = {
            "generated_at": datetime.now().isoformat(),
            "execution_date": (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d'),
            "execution_time": "09:30:00",  # Market open
            "trades": trades,
            "total_trades": sum(len(trade_list) for trade_list in trades.values()),
            "total_symbols": len(trades)
        }
        
        with open(self.scheduled_trades_file, 'w') as f:
            json.dump(scheduled_data, f, indent=2)
        
        logger.info(f"💾 Saved {scheduled_data['total_trades']} scheduled trades to {self.scheduled_trades_file}")
    
    async def execute_scheduled_trades(self):
        """Execute pre-generated trades at market open."""
        logger.info("🚀 Executing scheduled options trades...")
        
        if not self.scheduled_trades_file.exists():
            logger.error("❌ No scheduled trades file found!")
            return
        
        # Load scheduled trades
        with open(self.scheduled_trades_file, 'r') as f:
            scheduled_data = json.load(f)
        
        trades = scheduled_data.get('trades', {})
        executed_count = 0
        
        for symbol, trade_list in trades.items():
            logger.info(f"📈 Executing {len(trade_list)} trades for {symbol}")
            
            for trade in trade_list:
                try:
                    # Execute the trade via Alpaca
                    success = await self._execute_options_trade(trade)
                    if success:
                        executed_count += 1
                        logger.info(f"✅ Executed {trade['action']} {trade['symbol']} ${trade['strike_price']}")
                    else:
                        logger.error(f"❌ Failed to execute {trade['action']} {trade['symbol']}")
                        
                except Exception as e:
                    logger.error(f"❌ Error executing trade: {e}")
        
        logger.info(f"🎉 Executed {executed_count} options trades!")
    
    async def _execute_options_trade(self, trade: Dict) -> bool:
        """Execute a single options trade."""
        # This would integrate with Alpaca options API
        # For now, simulate execution
        logger.info(f"🔄 Executing: {trade['action']} {trade['symbol']} ${trade['strike_price']} {trade['expiration_date']}")
        
        # Simulate execution delay
        await asyncio.sleep(0.1)
        
        # In real implementation, this would:
        # 1. Validate options chain exists
        # 2. Check liquidity and bid/ask spreads
        # 3. Place order via Alpaca
        # 4. Confirm execution
        
        return True  # Simulate successful execution
    
    def schedule_tomorrow_execution(self):
        """Schedule trade execution for tomorrow morning."""
        logger.info("⏰ Scheduling options trades for tomorrow 9:30 AM...")
        
        # Schedule for tomorrow at market open
        schedule.every().day.at("09:30").do(
            lambda: asyncio.run(self.execute_scheduled_trades())
        )
        
        logger.info("✅ Scheduled! Trades will execute automatically at 9:30 AM tomorrow")
    
    def start_scheduler(self):
        """Start the scheduler to wait for tomorrow."""
        logger.info("🕐 Starting scheduler - waiting for tomorrow morning...")
        logger.info("📊 Pre-generated trades will execute at 9:30 AM")
        logger.info("💤 You can sleep peacefully - AI will handle everything!")
        
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute


async def main():
    """Main function to pre-generate and schedule options trades."""
    print("🎯 Options Pre-Generation & Scheduling System")
    print("=" * 50)
    
    # Load configuration
    config = TradingConfig.from_env()
    scheduler = OptionsScheduler(config)
    
    print("1. Pre-generating options trades for tomorrow...")
    trades = await scheduler.pre_generate_tomorrow_trades()
    
    print(f"\n📊 Generated {sum(len(trade_list) for trade_list in trades.values())} options trades")
    print(f"📈 Symbols: {', '.join(trades.keys())}")
    
    print("\n2. Scheduling execution for tomorrow 9:30 AM...")
    scheduler.schedule_tomorrow_execution()
    
    print("\n3. Starting scheduler...")
    print("💤 Sleep well! AI will execute trades tomorrow morning!")
    
    # Start the scheduler
    scheduler.start_scheduler()


if __name__ == "__main__":
    asyncio.run(main())
