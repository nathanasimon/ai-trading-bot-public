#!/usr/bin/env python3
"""
Execute pre-generated options trades from scheduled_trades.json
"""

import asyncio
import json
import sys
from datetime import datetime
from typing import List, Dict
from alpaca.trading.client import TradingClient
from alpaca.trading.requests import MarketOrderRequest, LimitOrderRequest
from alpaca.trading.enums import OrderSide, TimeInForce, OrderClass, OrderType
from loguru import logger

# Initialize logger
logger.add("logs/trade_execution.log", rotation="1 day")

class TradeExecutor:
    """Executes pre-generated options trades through Alpaca API."""
    
    def __init__(self):
        """Initialize the trade executor with Alpaca credentials."""
        from config.settings import TradingConfig
        self.config = TradingConfig.from_env()
        
        # Initialize Alpaca client
        self.alpaca_client = TradingClient(
            api_key=self.config.alpaca_api_key,
            secret_key=self.config.alpaca_secret_key,
            paper=True  # Paper trading for safety
        )
        
        logger.info("Trade executor initialized with Alpaca paper trading")
    
    async def execute_trades(self, trades_file: str = "data/scheduled_trades.json"):
        """Execute all trades from the scheduled trades file."""
        try:
            # Load scheduled trades
            with open(trades_file, 'r') as f:
                data = json.load(f)
            
            trades = data.get('trades', {})
            total_trades = data.get('total_trades', 0)
            
            logger.info(f"🚀 Executing {total_trades} scheduled trades...")
            
            executed_count = 0
            failed_count = 0
            
            # Execute trades for each symbol
            for symbol, symbol_trades in trades.items():
                logger.info(f"📊 Executing {len(symbol_trades)} trades for {symbol}")
                
                for trade in symbol_trades:
                    try:
                        success = await self._execute_single_trade(symbol, trade)
                        if success:
                            executed_count += 1
                            logger.info(f"✅ Executed {trade['action']} {symbol} strike {trade['strike_price']}")
                        else:
                            failed_count += 1
                            logger.error(f"❌ Failed to execute {trade['action']} {symbol}")
                            
                    except Exception as e:
                        failed_count += 1
                        logger.error(f"❌ Error executing trade for {symbol}: {e}")
            
            logger.info(f"🎉 Execution complete! {executed_count} successful, {failed_count} failed")
            return executed_count, failed_count
            
        except FileNotFoundError:
            logger.error(f"❌ Scheduled trades file not found: {trades_file}")
            return 0, 0
        except Exception as e:
            logger.error(f"❌ Error loading trades: {e}")
            return 0, 0
    
    async def _execute_single_trade(self, symbol: str, trade: Dict) -> bool:
        """Execute a single options trade."""
        try:
            action = trade['action']
            strike_price = trade['strike_price']
            quantity = trade['quantity']
            expiration_date = trade['expiration_date']
            
            # For options trading, we need to construct the option symbol
            # Format: SYMBOL + YYMMDD + C/P + StrikePrice
            # Example: AAPL241018C00225000 for AAPL call strike 225 exp 10/18/24
            
            # Parse expiration date (assuming format like "2024-10-18")
            exp_date = datetime.strptime(expiration_date, "%Y-%m-%d")
            exp_str = exp_date.strftime("%y%m%d")
            
            # Determine option type (C for call, P for put)
            option_type = "C" if "call" in action else "P"
            
            # Format strike price (multiply by 1000 for options)
            strike_formatted = f"{int(strike_price * 1000):08d}"
            
            # Construct option symbol
            option_symbol = f"{symbol}{exp_str}{option_type}{strike_formatted}"
            
            logger.info(f"📋 Executing {action}: {quantity} contracts of {option_symbol}")
            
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
                symbol=option_symbol,
                qty=quantity,
                side=side,
                time_in_force=TimeInForce.DAY,
                order_class=OrderClass.SIMPLE
            )
            
            # Submit order
            order = self.alpaca_client.submit_order(order_request)
            
            logger.info(f"📤 Order submitted: {order.id} for {option_symbol}")
            logger.info(f"💰 Order status: {order.status}")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Error executing trade: {e}")
            return False
    
    def get_account_info(self):
        """Get account information to verify connection."""
        try:
            account = self.alpaca_client.get_account()
            logger.info(f"💰 Account Status: {account.status}")
            logger.info(f"💰 Buying Power: ${account.buying_power}")
            logger.info(f"💰 Portfolio Value: ${account.portfolio_value}")
            return account
        except Exception as e:
            logger.error(f"❌ Error getting account info: {e}")
            return None

async def main():
    """Main execution function."""
    print("🚀 AI Trading Bot - Executing Scheduled Trades")
    print("=" * 50)
    
    executor = TradeExecutor()
    
    # Check account status first
    print("📊 Checking account status...")
    account = executor.get_account_info()
    if not account:
        print("❌ Failed to connect to Alpaca. Check your API keys.")
        return
    
    print(f"✅ Connected to Alpaca (Paper Trading)")
    print(f"💰 Portfolio Value: ${account.portfolio_value}")
    print(f"💰 Buying Power: ${account.buying_power}")
    
    # Confirm execution
    print("\n⚠️  WARNING: This will execute REAL trades with REAL money!")
    print("(Currently in paper trading mode for safety)")
    
    confirm = input("\n🤔 Do you want to proceed? (yes/no): ").lower().strip()
    if confirm not in ['yes', 'y']:
        print("❌ Trade execution cancelled.")
        return
    
    # Execute trades
    print("\n🚀 Executing scheduled trades...")
    executed, failed = await executor.execute_trades()
    
    print(f"\n🎉 Execution Summary:")
    print(f"✅ Successful: {executed}")
    print(f"❌ Failed: {failed}")
    print(f"📊 Total: {executed + failed}")
    
    if executed > 0:
        print("\n💡 Check your Alpaca dashboard to see executed trades!")
        print("📋 Check logs/trade_execution.log for detailed logs")

if __name__ == "__main__":
    asyncio.run(main())

