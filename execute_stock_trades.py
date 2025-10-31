#!/usr/bin/env python3
"""
Execute pre-generated trades as STOCK trades instead of options
(Since options aren't available in Alpaca paper trading)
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
logger.add("logs/stock_trade_execution.log", rotation="1 day")

class StockTradeExecutor:
    """Executes pre-generated trades as stock trades through Alpaca API."""
    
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
        
        logger.info("Stock trade executor initialized with Alpaca paper trading")
    
    async def execute_trades_as_stocks(self, trades_file: str = "data/scheduled_trades.json"):
        """Execute all trades as stock trades instead of options."""
        try:
            # Load scheduled trades
            with open(trades_file, 'r') as f:
                data = json.load(f)
            
            trades = data.get('trades', {})
            total_trades = data.get('total_trades', 0)
            
            logger.info(f"🚀 Converting {total_trades} options trades to stock trades...")
            
            executed_count = 0
            failed_count = 0
            
            # Execute trades for each symbol
            for symbol, symbol_trades in trades.items():
                logger.info(f"📊 Converting {len(symbol_trades)} trades for {symbol}")
                
                for trade in symbol_trades:
                    try:
                        success = await self._execute_stock_trade(symbol, trade)
                        if success:
                            executed_count += 1
                            logger.info(f"✅ Executed stock trade: {trade['action']} {symbol}")
                        else:
                            failed_count += 1
                            logger.error(f"❌ Failed to execute stock trade: {trade['action']} {symbol}")
                            
                    except Exception as e:
                        failed_count += 1
                        logger.error(f"❌ Error executing stock trade for {symbol}: {e}")
            
            logger.info(f"🎉 Stock execution complete! {executed_count} successful, {failed_count} failed")
            return executed_count, failed_count
            
        except FileNotFoundError:
            logger.error(f"❌ Scheduled trades file not found: {trades_file}")
            return 0, 0
        except Exception as e:
            logger.error(f"❌ Error loading trades: {e}")
            return 0, 0
    
    async def _execute_stock_trade(self, symbol: str, trade: Dict) -> bool:
        """Execute a single trade as a stock trade."""
        try:
            action = trade['action']
            quantity = trade['quantity']
            confidence = trade.get('confidence', 0.5)
            
            # Convert options strategy to stock strategy
            if "buy_call" in action or "buy_straddle" in action:
                # Buy calls/straddles = Buy stock
                side = OrderSide.BUY
                stock_action = "BUY"
            elif "sell_put" in action:
                # Sell puts = Buy stock (cash-secured put)
                side = OrderSide.BUY
                stock_action = "BUY"
            elif "buy_put" in action:
                # Buy puts = Sell stock (short)
                side = OrderSide.SELL
                stock_action = "SELL"
            else:
                logger.error(f"❌ Unknown action: {action}")
                return False
            
            # Adjust quantity based on confidence (reduce risk)
            adjusted_qty = max(1, int(quantity * confidence))
            
            logger.info(f"📋 Executing stock trade: {stock_action} {adjusted_qty} shares of {symbol}")
            logger.info(f"📊 Original: {action} {quantity} contracts -> Stock: {stock_action} {adjusted_qty} shares")
            logger.info(f"🎯 Confidence: {confidence:.2f}")
            
            # Create market order for stock
            order_request = MarketOrderRequest(
                symbol=symbol,
                qty=adjusted_qty,
                side=side,
                time_in_force=TimeInForce.DAY,
                order_class=OrderClass.SIMPLE
            )
            
            # Submit order
            order = self.alpaca_client.submit_order(order_request)
            
            logger.info(f"📤 Order submitted: {order.id} for {symbol}")
            logger.info(f"💰 Order status: {order.status}")
            logger.info(f"💰 Order side: {order.side}")
            logger.info(f"💰 Order qty: {order.qty}")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Error executing stock trade: {e}")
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
    print("🚀 AI Trading Bot - Executing Trades as STOCKS")
    print("=" * 50)
    print("📝 Note: Converting options trades to stock trades")
    print("⚠️  Options not available in Alpaca paper trading")
    print()
    
    executor = StockTradeExecutor()
    
    # Check account status first
    print("📊 Checking account status...")
    account = executor.get_account_info()
    if not account:
        print("❌ Failed to connect to Alpaca. Check your API keys.")
        return
    
    print(f"✅ Connected to Alpaca (Paper Trading)")
    print(f"💰 Portfolio Value: ${account.portfolio_value}")
    print(f"💰 Buying Power: ${account.buying_power}")
    
    # Execute trades automatically
    print("\n🚀 Converting and executing trades as stocks...")
    print("⚠️  Running in PAPER TRADING mode for safety")
    
    executed, failed = await executor.execute_trades_as_stocks()
    
    print(f"\n🎉 Execution Summary:")
    print(f"✅ Successful: {executed}")
    print(f"❌ Failed: {failed}")
    print(f"📊 Total: {executed + failed}")
    
    if executed > 0:
        print("\n💡 Check your Alpaca dashboard to see executed stock trades!")
        print("📋 Check logs/stock_trade_execution.log for detailed logs")
        print("\n📝 Note: These were converted from options strategies to stock trades")
    
    return executed, failed

if __name__ == "__main__":
    asyncio.run(main())

