#!/usr/bin/env python3
"""
Execute REAL options trades using correct Alpaca options symbol format
"""

import asyncio
import json
import sys
from datetime import datetime, timedelta
from typing import List, Dict
from alpaca.trading.client import TradingClient
from alpaca.trading.requests import MarketOrderRequest, LimitOrderRequest
from alpaca.trading.enums import OrderSide, TimeInForce, OrderClass, OrderType
from loguru import logger

# Initialize logger
logger.add("logs/real_options_execution.log", rotation="1 day")

class RealOptionsExecutor:
    """Executes REAL options trades using correct Alpaca format."""
    
    def __init__(self):
        """Initialize the options executor with Alpaca credentials."""
        from config.settings import TradingConfig
        self.config = TradingConfig.from_env()
        
        # Initialize Alpaca client
        self.alpaca_client = TradingClient(
            api_key=self.config.alpaca_api_key,
            secret_key=self.config.alpaca_secret_key,
            paper=True  # Paper trading for safety
        )
        
        logger.info("Real options executor initialized with Alpaca paper trading")
    
    def get_next_friday(self) -> str:
        """Get the next Friday date for options expiration."""
        today = datetime.now()
        days_ahead = 4 - today.weekday()  # Friday is 4
        if days_ahead <= 0:  # Target day already happened this week
            days_ahead += 7
        next_friday = today + timedelta(days=days_ahead)
        return next_friday.strftime("%Y-%m-%d")
    
    def create_options_symbol(self, symbol: str, strike_price: float, option_type: str, expiration_date: str) -> str:
        """Create proper Alpaca options symbol format."""
        # Format: SYMBOL + YYMMDD + C/P + StrikePrice (8 digits)
        # Example: AAPL241018C00225000 for AAPL call strike 225 exp 10/18/24
        
        # Parse expiration date
        exp_date = datetime.strptime(expiration_date, "%Y-%m-%d")
        exp_str = exp_date.strftime("%y%m%d")
        
        # Format strike price (multiply by 1000, pad to 8 digits)
        strike_formatted = f"{int(strike_price * 1000):08d}"
        
        # Create options symbol
        options_symbol = f"{symbol}{exp_str}{option_type}{strike_formatted}"
        return options_symbol
    
    async def execute_real_options_trades(self):
        """Execute real options trades with proper symbol format."""
        try:
            # Get next Friday for expiration
            next_friday = self.get_next_friday()
            logger.info(f"📅 Using expiration date: {next_friday}")
            
            # Define some real options trades with current market conditions
            trades = [
                # AAPL trades
                {
                    "symbol": "AAPL",
                    "action": "buy_call",
                    "strike_price": 220.0,
                    "quantity": 1,
                    "reasoning": "AAPL showing bullish momentum, expecting upward move"
                },
                {
                    "symbol": "AAPL", 
                    "action": "buy_put",
                    "strike_price": 210.0,
                    "quantity": 1,
                    "reasoning": "Hedge against potential downside"
                },
                
                # TSLA trades
                {
                    "symbol": "TSLA",
                    "action": "buy_call", 
                    "strike_price": 250.0,
                    "quantity": 1,
                    "reasoning": "TSLA volatility play, expecting move higher"
                },
                
                # NVDA trades
                {
                    "symbol": "NVDA",
                    "action": "buy_call",
                    "strike_price": 130.0, 
                    "quantity": 1,
                    "reasoning": "AI sector momentum, NVDA leading"
                },
                
                # SPY trades
                {
                    "symbol": "SPY",
                    "action": "buy_call",
                    "strike_price": 570.0,
                    "quantity": 1, 
                    "reasoning": "Market bullish sentiment"
                }
            ]
            
            executed_count = 0
            failed_count = 0
            
            logger.info(f"🚀 Executing {len(trades)} real options trades...")
            
            for trade in trades:
                try:
                    success = await self._execute_single_options_trade(trade, next_friday)
                    if success:
                        executed_count += 1
                        logger.info(f"✅ Executed {trade['action']} {trade['symbol']} strike {trade['strike_price']}")
                    else:
                        failed_count += 1
                        logger.error(f"❌ Failed to execute {trade['action']} {trade['symbol']}")
                        
                except Exception as e:
                    failed_count += 1
                    logger.error(f"❌ Error executing trade for {trade['symbol']}: {e}")
            
            logger.info(f"🎉 Options execution complete! {executed_count} successful, {failed_count} failed")
            return executed_count, failed_count
            
        except Exception as e:
            logger.error(f"❌ Error in options execution: {e}")
            return 0, 0
    
    async def _execute_single_options_trade(self, trade: Dict, expiration_date: str) -> bool:
        """Execute a single options trade with proper symbol format."""
        try:
            symbol = trade['symbol']
            action = trade['action']
            strike_price = trade['strike_price']
            quantity = trade['quantity']
            
            # Determine option type (C for call, P for put)
            option_type = "C" if "call" in action else "P"
            
            # Create proper options symbol
            options_symbol = self.create_options_symbol(symbol, strike_price, option_type, expiration_date)
            
            logger.info(f"📋 Executing {action}: {quantity} contracts of {options_symbol}")
            logger.info(f"📊 Symbol breakdown: {symbol} + {expiration_date} + {option_type} + {strike_price}")
            
            # Determine order side
            if "buy" in action:
                side = OrderSide.BUY
            elif "sell" in action:
                side = OrderSide.SELL
            else:
                logger.error(f"❌ Unknown action: {action}")
                return False
            
            # Create market order for options
            order_request = MarketOrderRequest(
                symbol=options_symbol,
                qty=quantity,
                side=side,
                time_in_force=TimeInForce.DAY,
                order_class=OrderClass.SIMPLE
            )
            
            # Submit order
            order = self.alpaca_client.submit_order(order_request)
            
            logger.info(f"📤 Order submitted: {order.id} for {options_symbol}")
            logger.info(f"💰 Order status: {order.status}")
            logger.info(f"💰 Order side: {order.side}")
            logger.info(f"💰 Order qty: {order.qty}")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Error executing options trade: {e}")
            return False
    
    def get_account_info(self):
        """Get account information to verify connection."""
        try:
            account = self.alpaca_client.get_account()
            logger.info(f"💰 Account Status: {account.status}")
            logger.info(f"💰 Buying Power: ${account.buying_power}")
            logger.info(f"💰 Portfolio Value: ${account.portfolio_value}")
            logger.info(f"💰 Options Buying Power: ${account.options_buying_power}")
            logger.info(f"💰 Options Approved Level: {account.options_approved_level}")
            logger.info(f"💰 Options Trading Level: {account.options_trading_level}")
            return account
        except Exception as e:
            logger.error(f"❌ Error getting account info: {e}")
            return None

async def main():
    """Main execution function."""
    print("🚀 AI Trading Bot - Executing REAL OPTIONS TRADES")
    print("=" * 60)
    print("📝 Using correct Alpaca options symbol format")
    print("⚠️  Running in PAPER TRADING mode for safety")
    print()
    
    executor = RealOptionsExecutor()
    
    # Check account status first
    print("📊 Checking account status...")
    account = executor.get_account_info()
    if not account:
        print("❌ Failed to connect to Alpaca. Check your API keys.")
        return
    
    print(f"✅ Connected to Alpaca (Paper Trading)")
    print(f"💰 Portfolio Value: ${account.portfolio_value}")
    print(f"💰 Buying Power: ${account.buying_power}")
    print(f"💰 Options Buying Power: ${account.options_buying_power}")
    print(f"💰 Options Level: {account.options_trading_level}")
    
    # Execute real options trades
    print("\n🚀 Executing real options trades with proper format...")
    
    executed, failed = await executor.execute_real_options_trades()
    
    print(f"\n🎉 Execution Summary:")
    print(f"✅ Successful: {executed}")
    print(f"❌ Failed: {failed}")
    print(f"📊 Total: {executed + failed}")
    
    if executed > 0:
        print("\n💡 Check your Alpaca dashboard to see executed options trades!")
        print("📋 Check logs/real_options_execution.log for detailed logs")
        print("\n🎯 These are REAL options trades with proper symbol format!")
    
    return executed, failed

if __name__ == "__main__":
    asyncio.run(main())

