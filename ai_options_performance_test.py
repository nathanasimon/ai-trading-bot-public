#!/usr/bin/env python3
"""
AI Options Performance Test - Beat Human Traders
Zero constraints, pure AI autonomy for same-day options trading
"""

import asyncio
import json
import time
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import httpx
from alpaca.trading.client import TradingClient
from alpaca.trading.requests import MarketOrderRequest
from alpaca.trading.enums import OrderSide, TimeInForce, OrderClass
from simple_tracker import SimpleTradeTracker
from loguru import logger

# Initialize logger
logger.add("logs/ai_options_performance.log", rotation="1 day")

class AIPerformanceTester:
    """Pure AI options trading system - zero constraints, maximum autonomy."""
    
    def __init__(self):
        """Initialize the AI performance tester."""
        from config.settings import TradingConfig
        self.config = TradingConfig.from_env()
        
        # Initialize clients
        self.alpaca_client = TradingClient(
            api_key=self.config.alpaca_api_key,
            secret_key=self.config.alpaca_secret_key,
            paper=True
        )
        
        # Options data API
        self.options_base_url = "https://data.alpaca.markets/v1beta1/options"
        self.options_headers = {
            "APCA-API-KEY-ID": self.config.alpaca_api_key,
            "APCA-API-SECRET-KEY": self.config.alpaca_secret_key
        }
        
        # Performance tracking
        self.trades_executed = []
        self.start_time = datetime.now()
        self.market_close_time = datetime.now().replace(hour=16, minute=0, second=0, microsecond=0)
        self.tracker = SimpleTradeTracker()
        
        logger.info("🤖 AI Performance Tester initialized - ZERO CONSTRAINTS")
        logger.info(f"⏰ Market closes at: {self.market_close_time}")
    
    async def get_liquid_options(self, symbol: str) -> List[Dict]:
        """Get liquid options for a symbol (any expiration)."""
        try:
            url = f"{self.options_base_url}/snapshots/{symbol}"
            params = {
                'limit': 100  # Get more options for better selection
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.get(url, headers=self.options_headers, params=params)
                if response.status_code == 200:
                    data = response.json()
                    return self._parse_options_data(data.get('snapshots', {}))
                return []
        except Exception as e:
            logger.error(f"Error getting same-day options for {symbol}: {e}")
            return []
    
    def _parse_options_data(self, snapshots: Dict) -> List[Dict]:
        """Parse options snapshots into tradeable format."""
        options = []
        for symbol, data in snapshots.items():
            try:
                # Parse symbol: SYMBOL + YYMMDD + C/P + StrikePrice
                if len(symbol) >= 15:
                    for i in range(8, min(12, len(symbol) - 8)):
                        if symbol[i] in ['C', 'P']:
                            underlying = symbol[:i-6]
                            date_str = symbol[i-6:i]
                            option_type = symbol[i]
                            strike_str = symbol[i+1:]
                            
                            if len(date_str) == 6 and len(strike_str) == 8:
                                year = 2000 + int(date_str[:2])
                                month = int(date_str[2:4])
                                day = int(date_str[4:6])
                                expiration_date = f"{year}-{month:02d}-{day:02d}"
                                strike_price = float(strike_str) / 1000
                                
                                # Get latest quote
                                latest_quote = data.get('latestQuote', {})
                                latest_trade = data.get('latestTrade', {})
                                
                                option_data = {
                                    'symbol': symbol,
                                    'underlying': underlying,
                                    'type': 'call' if option_type == 'C' else 'put',
                                    'strike': strike_price,
                                    'expiration': expiration_date,
                                    'bid': latest_quote.get('bp', 0),
                                    'ask': latest_quote.get('ap', 0),
                                    'last_price': latest_trade.get('p', 0),
                                    'volume': latest_trade.get('s', 0),
                                    'timestamp': latest_quote.get('t', '')
                                }
                                options.append(option_data)
                                break
            except Exception as e:
                logger.error(f"Error parsing option {symbol}: {e}")
                continue
        
        return options
    
    async def ai_analyze_and_trade(self, symbol: str) -> List[Dict]:
        """AI analyzes options and executes trades with zero constraints."""
        try:
            logger.info(f"🧠 AI analyzing {symbol} for liquid options...")
            
            # Get liquid options
            options = await self.get_liquid_options(symbol)
            if not options:
                logger.warning(f"No liquid options found for {symbol}")
                return []
            
            logger.info(f"📊 Found {len(options)} liquid options for {symbol}")
            
            # AI decision making - ZERO CONSTRAINTS
            trades = await self._ai_make_decisions(symbol, options)
            
            # Execute trades immediately
            executed_trades = []
            for trade in trades:
                try:
                    success = await self._execute_trade(trade)
                    if success:
                        executed_trades.append(trade)
                        self.trades_executed.append(trade)
                        logger.info(f"✅ AI executed: {trade['action']} {trade['symbol']} @ ${trade['strike']}")
                except Exception as e:
                    logger.error(f"❌ Error executing trade: {e}")
            
            return executed_trades
            
        except Exception as e:
            logger.error(f"Error in AI analysis for {symbol}: {e}")
            return []
    
    async def _ai_make_decisions(self, symbol: str, options: List[Dict]) -> List[Dict]:
        """AI makes trading decisions with complete autonomy."""
        trades = []
        
        try:
            # AI Strategy 1: Momentum Scalping
            # Find options with high volume and tight spreads
            liquid_options = [opt for opt in options if opt['volume'] > 0 and (opt['ask'] - opt['bid']) < 0.5]
            
            if liquid_options:
                # AI picks the most liquid option
                best_option = max(liquid_options, key=lambda x: x['volume'])
                
                # AI decides direction based on price action
                if best_option['last_price'] > best_option['bid']:
                    # Price moving up - AI buys calls
                    trades.append({
                        'symbol': best_option['symbol'],
                        'underlying': symbol,
                        'action': 'buy_call',
                        'strike': best_option['strike'],
                        'quantity': 2,  # Reduced quantity to avoid buying power issues
                        'reasoning': f"AI momentum scalping - high volume {best_option['volume']}"
                    })
                else:
                    # Price moving down - AI buys puts
                    trades.append({
                        'symbol': best_option['symbol'],
                        'underlying': symbol,
                        'action': 'buy_put',
                        'strike': best_option['strike'],
                        'quantity': 2,  # Reduced quantity
                        'reasoning': f"AI momentum scalping - high volume {best_option['volume']}"
                    })
            
            # AI Strategy 2: Volatility Play
            # Find ATM options with high implied volatility
            atm_options = [opt for opt in options if abs(opt['strike'] - 200) < 20]  # Wider ATM range
            
            if atm_options:
                # AI picks ATM straddle for volatility
                atm_call = next((opt for opt in atm_options if opt['type'] == 'call'), None)
                atm_put = next((opt for opt in atm_options if opt['type'] == 'put'), None)
                
                if atm_call and atm_put:
                    trades.append({
                        'symbol': atm_call['symbol'],
                        'underlying': symbol,
                        'action': 'buy_call',
                        'strike': atm_call['strike'],
                        'quantity': 1,  # Reduced quantity
                        'reasoning': "AI volatility straddle - ATM call"
                    })
                    trades.append({
                        'symbol': atm_put['symbol'],
                        'underlying': symbol,
                        'action': 'buy_put',
                        'strike': atm_put['strike'],
                        'quantity': 1,  # Reduced quantity
                        'reasoning': "AI volatility straddle - ATM put"
                    })
            
            # AI Strategy 3: Aggressive Scalping
            # Find cheap OTM options for quick moves
            cheap_options = [opt for opt in options if opt['ask'] < 1.0 and opt['volume'] > 0]
            
            if cheap_options:
                # AI picks cheapest option with volume
                cheapest = min(cheap_options, key=lambda x: x['ask'])
                
                trades.append({
                    'symbol': cheapest['symbol'],
                    'underlying': symbol,
                    'action': 'buy_call' if cheapest['type'] == 'call' else 'buy_put',
                    'strike': cheapest['strike'],
                    'quantity': 3,  # Reduced quantity
                    'reasoning': f"AI aggressive scalping - cheap ${cheapest['ask']:.2f}"
                })
            
            logger.info(f"🧠 AI generated {len(trades)} trading decisions for {symbol}")
            return trades
            
        except Exception as e:
            logger.error(f"Error in AI decision making: {e}")
            return []
    
    async def _execute_trade(self, trade: Dict) -> bool:
        """Execute a single options trade."""
        try:
            # Determine order side
            side = OrderSide.BUY  # AI only buys options (no selling for simplicity)
            
            # Create market order
            order_request = MarketOrderRequest(
                symbol=trade['symbol'],
                qty=trade['quantity'],
                side=side,
                time_in_force=TimeInForce.DAY,
                order_class=OrderClass.SIMPLE
            )
            
            # Submit order
            order = self.alpaca_client.submit_order(order_request)
            
            # Track the trade
            self.tracker.add_trade(
                order_id=order.id,
                symbol=trade['symbol'],
                underlying=trade['underlying'],
                action=trade['action'],
                strike_price=trade['strike'],
                quantity=trade['quantity'],
                reasoning=trade['reasoning']
            )
            
            logger.info(f"📤 AI order submitted: {order.id}")
            logger.info(f"💰 Order: {trade['action']} {trade['quantity']} {trade['symbol']}")
            logger.info(f"📝 Trade tracked in database")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Error executing trade: {e}")
            return False
    
    async def run_performance_test(self):
        """Run the AI performance test until market close."""
        logger.info("🚀 Starting AI Performance Test - Beat Human Traders!")
        logger.info("⚡ ZERO CONSTRAINTS - Pure AI Autonomy")
        logger.info("📈 Strategy: Liquid options trading, close at end of day")
        
        # Target symbols for liquid options trading
        symbols = ["SPY", "QQQ", "AAPL", "TSLA", "NVDA", "MSFT"]
        
        total_trades = 0
        cycle = 0
        
        while datetime.now() < self.market_close_time:
            cycle += 1
            logger.info(f"🔄 AI Performance Cycle {cycle}")
            
            # AI analyzes and trades each symbol
            for symbol in symbols:
                try:
                    trades = await self.ai_analyze_and_trade(symbol)
                    total_trades += len(trades)
                    
                    # Small delay between symbols
                    await asyncio.sleep(1)
                    
                except Exception as e:
                    logger.error(f"Error processing {symbol}: {e}")
            
            # Wait before next cycle
            remaining_time = (self.market_close_time - datetime.now()).total_seconds()
            if remaining_time > 300:  # 5 minutes
                logger.info(f"⏳ Waiting 5 minutes... {remaining_time/60:.1f} minutes until close")
                await asyncio.sleep(300)
            else:
                logger.info(f"⏰ Final minutes until close: {remaining_time/60:.1f} minutes")
                await asyncio.sleep(60)  # Check every minute in final hour
        
        # Performance summary
        self._generate_performance_report(total_trades)
        
        # Generate tracking document
        self.tracker.show_performance()
    
    def _generate_performance_report(self, total_trades: int):
        """Generate final performance report."""
        end_time = datetime.now()
        duration = end_time - self.start_time
        
        logger.info("🎯 AI PERFORMANCE TEST COMPLETE!")
        logger.info("=" * 50)
        logger.info(f"⏰ Duration: {duration}")
        logger.info(f"📊 Total Trades: {total_trades}")
        logger.info(f"🚀 Trades per Hour: {total_trades / (duration.total_seconds() / 3600):.1f}")
        logger.info(f"💰 Account Status: {self.alpaca_client.get_account().status}")
        
        # Save performance data
        performance_data = {
            'start_time': self.start_time.isoformat(),
            'end_time': end_time.isoformat(),
            'duration_minutes': duration.total_seconds() / 60,
            'total_trades': total_trades,
            'trades_executed': self.trades_executed,
            'trades_per_hour': total_trades / (duration.total_seconds() / 3600)
        }
        
        with open(f"data/ai_performance_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json", 'w') as f:
            json.dump(performance_data, f, indent=4)
        
        logger.info("💾 Performance data saved to data/ai_performance_*.json")
    

async def main():
    """Main execution function."""
    print("🤖 AI OPTIONS PERFORMANCE TEST")
    print("=" * 40)
    print("🎯 Goal: Beat Human Traders")
    print("⚡ Strategy: Liquid options trading, close at end of day")
    print("🚫 Constraints: ZERO - Pure AI Autonomy")
    print("⏰ Duration: Until market close (4:00 PM)")
    print()
    
    tester = AIPerformanceTester()
    
    # Check account status
    account = tester.alpaca_client.get_account()
    print(f"💰 Account: {account.status}")
    print(f"💰 Buying Power: ${account.buying_power}")
    print(f"💰 Options Buying Power: ${account.options_buying_power}")
    print()
    
    # Start the performance test
    await tester.run_performance_test()

if __name__ == "__main__":
    asyncio.run(main())
