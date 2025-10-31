#!/usr/bin/env python3
"""
AI Short-Term Options Performance Tracker
Tracks specific trades from AI performance test
"""

import json
import sqlite3
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from loguru import logger

class ShortTermTradeTracker:
    """Tracks short-term options trades from AI performance test."""
    
    def __init__(self, db_path: str = "data/short_term_trades.db"):
        self.db_path = db_path
        self._initialize_db()
        logger.info("📊 Short-term trade tracker initialized")
    
    def _initialize_db(self):
        """Initialize database for tracking short-term trades."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Table for tracking individual trades
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS short_term_trades (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_id TEXT UNIQUE NOT NULL,
                    symbol TEXT NOT NULL,
                    underlying TEXT NOT NULL,
                    action TEXT NOT NULL,
                    strike_price REAL NOT NULL,
                    quantity INTEGER NOT NULL,
                    entry_time TEXT NOT NULL,
                    entry_price REAL,
                    reasoning TEXT,
                    status TEXT DEFAULT 'open',
                    exit_time TEXT,
                    exit_price REAL,
                    pnl REAL,
                    pnl_percent REAL
                )
            """)
            
            # Table for performance summaries
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS performance_summary (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    total_trades INTEGER,
                    open_trades INTEGER,
                    closed_trades INTEGER,
                    total_pnl REAL,
                    win_rate REAL,
                    avg_pnl_per_trade REAL,
                    best_trade_pnl REAL,
                    worst_trade_pnl REAL
                )
            """)
            
            conn.commit()
    
    def add_trade(self, order_id: str, symbol: str, underlying: str, action: str, 
                  strike_price: float, quantity: int, reasoning: str = ""):
        """Add a new short-term trade to tracking."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT OR REPLACE INTO short_term_trades 
                    (order_id, symbol, underlying, action, strike_price, quantity, 
                     entry_time, reasoning, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'open')
                """, (order_id, symbol, underlying, action, strike_price, quantity, 
                      datetime.now().isoformat(), reasoning))
                conn.commit()
            
            logger.info(f"📝 Added trade: {action} {quantity} {symbol} @ ${strike_price}")
            
        except Exception as e:
            logger.error(f"Error adding trade: {e}")
    
    def update_trade_entry_price(self, order_id: str, entry_price: float):
        """Update trade with entry price."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE short_term_trades 
                    SET entry_price = ? 
                    WHERE order_id = ?
                """, (entry_price, order_id))
                conn.commit()
            
            logger.info(f"💰 Updated entry price for {order_id}: ${entry_price}")
            
        except Exception as e:
            logger.error(f"Error updating entry price: {e}")
    
    def close_trade(self, order_id: str, exit_price: float):
        """Close a trade and calculate P&L."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Get trade details
                cursor.execute("""
                    SELECT entry_price, quantity, action FROM short_term_trades 
                    WHERE order_id = ?
                """, (order_id,))
                result = cursor.fetchone()
                
                if result:
                    entry_price, quantity, action = result
                    
                    # Calculate P&L
                    if action == 'buy_call' or action == 'buy_put':
                        pnl = (exit_price - entry_price) * quantity
                    else:
                        pnl = (entry_price - exit_price) * quantity
                    
                    pnl_percent = (pnl / (entry_price * quantity)) * 100 if entry_price > 0 else 0
                    
                    # Update trade
                    cursor.execute("""
                        UPDATE short_term_trades 
                        SET exit_time = ?, exit_price = ?, pnl = ?, pnl_percent = ?, status = 'closed'
                        WHERE order_id = ?
                    """, (datetime.now().isoformat(), exit_price, pnl, pnl_percent, order_id))
                    conn.commit()
                    
                    logger.info(f"🔒 Closed trade {order_id}: P&L ${pnl:.2f} ({pnl_percent:.1f}%)")
                    
        except Exception as e:
            logger.error(f"Error closing trade: {e}")
    
    def get_open_trades(self) -> List[Dict]:
        """Get all open trades."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT order_id, symbol, underlying, action, strike_price, quantity, 
                       entry_time, entry_price, reasoning
                FROM short_term_trades 
                WHERE status = 'open'
                ORDER BY entry_time DESC
            """)
            
            columns = [description[0] for description in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    def get_all_trades(self) -> List[Dict]:
        """Get all trades (open and closed)."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM short_term_trades 
                ORDER BY entry_time DESC
            """)
            
            columns = [description[0] for description in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    def get_performance_summary(self) -> Dict:
        """Get current performance summary."""
        trades = self.get_all_trades()
        
        if not trades:
            return {
                'total_trades': 0,
                'open_trades': 0,
                'closed_trades': 0,
                'total_pnl': 0.0,
                'win_rate': 0.0,
                'avg_pnl_per_trade': 0.0,
                'best_trade_pnl': 0.0,
                'worst_trade_pnl': 0.0
            }
        
        open_trades = [t for t in trades if t['status'] == 'open']
        closed_trades = [t for t in trades if t['status'] == 'closed']
        
        total_pnl = sum(t['pnl'] or 0 for t in closed_trades)
        winning_trades = [t for t in closed_trades if (t['pnl'] or 0) > 0]
        
        return {
            'total_trades': len(trades),
            'open_trades': len(open_trades),
            'closed_trades': len(closed_trades),
            'total_pnl': total_pnl,
            'win_rate': len(winning_trades) / len(closed_trades) * 100 if closed_trades else 0,
            'avg_pnl_per_trade': total_pnl / len(closed_trades) if closed_trades else 0,
            'best_trade_pnl': max((t['pnl'] or 0) for t in closed_trades) if closed_trades else 0,
            'worst_trade_pnl': min((t['pnl'] or 0) for t in closed_trades) if closed_trades else 0
        }
    
    def save_performance_summary(self):
        """Save current performance summary to database."""
        summary = self.get_performance_summary()
        summary['timestamp'] = datetime.now().isoformat()
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO performance_summary 
                (timestamp, total_trades, open_trades, closed_trades, total_pnl, 
                 win_rate, avg_pnl_per_trade, best_trade_pnl, worst_trade_pnl)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                summary['timestamp'], summary['total_trades'], summary['open_trades'],
                summary['closed_trades'], summary['total_pnl'], summary['win_rate'],
                summary['avg_pnl_per_trade'], summary['best_trade_pnl'], summary['worst_trade_pnl']
            ))
            conn.commit()
    
    def export_trades_report(self, filename: str = None):
        """Export detailed trades report to JSON."""
        if not filename:
            filename = f"data/short_term_trades_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        report = {
            'generated_at': datetime.now().isoformat(),
            'performance_summary': self.get_performance_summary(),
            'all_trades': self.get_all_trades(),
            'open_trades': self.get_open_trades()
        }
        
        with open(filename, 'w') as f:
            json.dump(report, f, indent=4)
        
        logger.info(f"📊 Trades report exported to: {filename}")
        return filename

def generate_tracking_document():
    """Generate a human-readable tracking document."""
    tracker = ShortTermTradeTracker()
    summary = tracker.get_performance_summary()
    open_trades = tracker.get_open_trades()
    
    doc = f"""
# AI SHORT-TERM OPTIONS PERFORMANCE TRACKER
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 📊 PERFORMANCE SUMMARY
- **Total Trades**: {summary['total_trades']}
- **Open Trades**: {summary['open_trades']}
- **Closed Trades**: {summary['closed_trades']}
- **Total P&L**: ${summary['total_pnl']:.2f}
- **Win Rate**: {summary['win_rate']:.1f}%
- **Avg P&L per Trade**: ${summary['avg_pnl_per_trade']:.2f}
- **Best Trade**: ${summary['best_trade_pnl']:.2f}
- **Worst Trade**: ${summary['worst_trade_pnl']:.2f}

## 🔥 CURRENTLY OPEN TRADES
"""
    
    if open_trades:
        for trade in open_trades:
            doc += f"""
### {trade['symbol']} - {trade['action'].upper()}
- **Strike**: ${trade['strike_price']}
- **Quantity**: {trade['quantity']}
- **Entry Time**: {trade['entry_time']}
- **Entry Price**: ${trade['entry_price'] or 'Pending'}
- **Reasoning**: {trade['reasoning']}
"""
    else:
        doc += "\n*No open trades*\n"
    
    doc += f"""
## 📈 TRACKING DETAILS
- **Database**: data/short_term_trades.db
- **Strategy**: Short-term options scalping
- **Duration**: Until market close
- **AI Autonomy**: Complete (zero constraints)

## 🎯 GOAL
Beat human traders in short-term options performance
"""
    
    # Save document
    filename = f"data/AI_PERFORMANCE_TRACKER_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    with open(filename, 'w') as f:
        f.write(doc)
    
    print(doc)
    logger.info(f"📋 Tracking document saved to: {filename}")
    return filename

if __name__ == "__main__":
    generate_tracking_document()

