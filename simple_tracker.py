#!/usr/bin/env python3
"""
Simple CSV tracker for AI short-term options trades
"""

import csv
import os
from datetime import datetime
from typing import Dict, List

class SimpleTradeTracker:
    """Simple CSV-based trade tracker."""
    
    def __init__(self, csv_file: str = "data/ai_short_term_trades.csv"):
        self.csv_file = csv_file
        self._ensure_csv_exists()
    
    def _ensure_csv_exists(self):
        """Create CSV file with headers if it doesn't exist."""
        if not os.path.exists(self.csv_file):
            with open(self.csv_file, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([
                    'timestamp', 'order_id', 'symbol', 'underlying', 'action', 
                    'strike_price', 'quantity', 'reasoning', 'status'
                ])
    
    def add_trade(self, order_id: str, symbol: str, underlying: str, action: str, 
                  strike_price: float, quantity: int, reasoning: str = ""):
        """Add a trade to the CSV file."""
        try:
            with open(self.csv_file, 'a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([
                    datetime.now().isoformat(),
                    order_id,
                    symbol,
                    underlying,
                    action,
                    strike_price,
                    quantity,
                    reasoning,
                    'open'
                ])
            print(f"📝 Tracked trade: {action} {quantity} {symbol} @ ${strike_price}")
        except Exception as e:
            print(f"❌ Error tracking trade: {e}")
    
    def get_trades(self) -> List[Dict]:
        """Get all trades from CSV."""
        trades = []
        try:
            with open(self.csv_file, 'r') as f:
                reader = csv.DictReader(f)
                trades = list(reader)
        except Exception as e:
            print(f"❌ Error reading trades: {e}")
        return trades
    
    def show_performance(self):
        """Show current performance summary."""
        trades = self.get_trades()
        
        if not trades:
            print("📊 No trades tracked yet")
            return
        
        open_trades = [t for t in trades if t['status'] == 'open']
        
        print(f"\n📊 AI SHORT-TERM TRADES PERFORMANCE")
        print("=" * 50)
        print(f"📈 Total Trades: {len(trades)}")
        print(f"🔥 Open Trades: {len(open_trades)}")
        print(f"📅 Started: {trades[0]['timestamp'] if trades else 'N/A'}")
        print(f"⏰ Last Trade: {trades[-1]['timestamp'] if trades else 'N/A'}")
        
        if open_trades:
            print(f"\n🔥 CURRENTLY OPEN TRADES:")
            for trade in open_trades[-5:]:  # Show last 5
                print(f"  • {trade['action'].upper()} {trade['quantity']} {trade['symbol']} @ ${trade['strike_price']}")
                print(f"    Reason: {trade['reasoning']}")
        
        print(f"\n📁 CSV File: {self.csv_file}")

if __name__ == "__main__":
    tracker = SimpleTradeTracker()
    tracker.show_performance()

