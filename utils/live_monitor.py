"""
Live performance monitoring and tracking system for AI trading bots.
"""

import asyncio
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Any
from dataclasses import dataclass, asdict
import sqlite3
from pathlib import Path

from loguru import logger
from rich.console import Console
from rich.table import Table
from rich.live import Live
from rich.panel import Panel
from rich.layout import Layout
from rich.text import Text

from config.settings import TradingConfig, BotConfig
from utils.scheduler import TradingScheduler


@dataclass
class PerformanceMetrics:
    """Performance metrics for a trading bot."""
    bot_name: str
    ai_model: str
    timestamp: datetime
    total_trades: int
    successful_trades: int
    failed_trades: int
    total_signals: int
    portfolio_value: float
    return_percentage: float
    max_drawdown: float
    win_rate: float
    avg_confidence: float
    last_trade_time: datetime
    signals_generated: int
    errors_count: int


@dataclass
class LiveData:
    """Live market data tracking."""
    symbol: str
    timestamp: datetime
    price: float
    volume: int
    change_percent: float
    news_count: int
    sentiment_score: float
    volatility: float


class PerformanceTracker:
    """Tracks and stores performance data."""
    
    def __init__(self, db_path: str = "data/performance.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(exist_ok=True)
        self._init_database()
    
    def _init_database(self):
        """Initialize SQLite database for performance tracking."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Performance metrics table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS performance_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bot_name TEXT NOT NULL,
                ai_model TEXT NOT NULL,
                timestamp DATETIME NOT NULL,
                total_trades INTEGER DEFAULT 0,
                successful_trades INTEGER DEFAULT 0,
                failed_trades INTEGER DEFAULT 0,
                total_signals INTEGER DEFAULT 0,
                portfolio_value REAL DEFAULT 1000.0,
                return_percentage REAL DEFAULT 0.0,
                max_drawdown REAL DEFAULT 0.0,
                win_rate REAL DEFAULT 0.0,
                avg_confidence REAL DEFAULT 0.0,
                last_trade_time DATETIME,
                signals_generated INTEGER DEFAULT 0,
                errors_count INTEGER DEFAULT 0
            )
        """)
        
        # Live data table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS live_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                timestamp DATETIME NOT NULL,
                price REAL NOT NULL,
                volume INTEGER DEFAULT 0,
                change_percent REAL DEFAULT 0.0,
                news_count INTEGER DEFAULT 0,
                sentiment_score REAL DEFAULT 0.0,
                volatility REAL DEFAULT 0.0
            )
        """)
        
        # Trading signals table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS trading_signals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bot_name TEXT NOT NULL,
                symbol TEXT NOT NULL,
                timestamp DATETIME NOT NULL,
                action TEXT NOT NULL,
                strike_price REAL NOT NULL,
                confidence REAL NOT NULL,
                reasoning TEXT,
                executed BOOLEAN DEFAULT FALSE,
                execution_time DATETIME,
                execution_price REAL,
                pnl REAL DEFAULT 0.0
            )
        """)
        
        conn.commit()
        conn.close()
    
    def save_performance_metrics(self, metrics: PerformanceMetrics):
        """Save performance metrics to database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO performance_metrics 
            (bot_name, ai_model, timestamp, total_trades, successful_trades, failed_trades,
             total_signals, portfolio_value, return_percentage, max_drawdown, win_rate,
             avg_confidence, last_trade_time, signals_generated, errors_count)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            metrics.bot_name, metrics.ai_model, metrics.timestamp,
            metrics.total_trades, metrics.successful_trades, metrics.failed_trades,
            metrics.total_signals, metrics.portfolio_value, metrics.return_percentage,
            metrics.max_drawdown, metrics.win_rate, metrics.avg_confidence,
            metrics.last_trade_time, metrics.signals_generated, metrics.errors_count
        ))
        
        conn.commit()
        conn.close()
    
    def save_live_data(self, data: LiveData):
        """Save live market data to database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO live_data 
            (symbol, timestamp, price, volume, change_percent, news_count, sentiment_score, volatility)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data.symbol, data.timestamp, data.price, data.volume,
            data.change_percent, data.news_count, data.sentiment_score, data.volatility
        ))
        
        conn.commit()
        conn.close()
    
    def save_trading_signal(self, bot_name: str, symbol: str, action: str, 
                           strike_price: float, confidence: float, reasoning: str = ""):
        """Save trading signal to database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO trading_signals 
            (bot_name, symbol, timestamp, action, strike_price, confidence, reasoning)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (bot_name, symbol, datetime.now(), action, strike_price, confidence, reasoning))
        
        conn.commit()
        conn.close()
    
    def get_latest_performance(self, bot_name: str = None) -> List[Dict]:
        """Get latest performance metrics."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if bot_name:
            cursor.execute("""
                SELECT * FROM performance_metrics 
                WHERE bot_name = ? 
                ORDER BY timestamp DESC LIMIT 1
            """, (bot_name,))
        else:
            cursor.execute("""
                SELECT * FROM performance_metrics 
                ORDER BY timestamp DESC
            """)
        
        columns = [description[0] for description in cursor.description]
        results = [dict(zip(columns, row)) for row in cursor.fetchall()]
        
        conn.close()
        return results
    
    def get_trading_signals(self, hours: int = 24) -> List[Dict]:
        """Get trading signals from last N hours."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        since = datetime.now() - timedelta(hours=hours)
        cursor.execute("""
            SELECT * FROM trading_signals 
            WHERE timestamp >= ? 
            ORDER BY timestamp DESC
        """, (since,))
        
        columns = [description[0] for description in cursor.description]
        results = [dict(zip(columns, row)) for row in cursor.fetchall()]
        
        conn.close()
        return results


class LiveMonitor:
    """Live monitoring dashboard for trading bots."""
    
    def __init__(self, scheduler: TradingScheduler, tracker: PerformanceTracker):
        self.scheduler = scheduler
        self.tracker = tracker
        self.console = Console()
        self.running = False
    
    def create_performance_table(self, performance_data: Dict) -> Table:
        """Create performance table for display."""
        table = Table(title="🤖 AI Trading Bot Performance")
        
        table.add_column("Bot Name", style="cyan", no_wrap=True)
        table.add_column("AI Model", style="magenta")
        table.add_column("Signals", justify="right", style="green")
        table.add_column("Trades", justify="right", style="blue")
        table.add_column("Win Rate", justify="right", style="yellow")
        table.add_column("Return %", justify="right", style="red")
        table.add_column("Confidence", justify="right", style="green")
        table.add_column("Status", style="white")
        
        for bot_name, data in performance_data.items():
            table.add_row(
                bot_name,
                data.get('ai_model', 'N/A'),
                str(data.get('total_signals', 0)),
                str(data.get('total_trades', 0)),
                f"{data.get('win_rate', 0):.1%}",
                f"{data.get('return_percentage', 0):.2f}%",
                f"{data.get('avg_confidence', 0):.2f}",
                "🟢 Active" if data.get('total_signals', 0) > 0 else "🔴 Inactive"
            )
        
        return table
    
    def create_signals_table(self, signals_data: List[Dict]) -> Table:
        """Create signals table for display."""
        table = Table(title="📊 Recent Trading Signals")
        
        table.add_column("Time", style="cyan")
        table.add_column("Bot", style="magenta")
        table.add_column("Symbol", style="green")
        table.add_column("Action", style="yellow")
        table.add_column("Strike", justify="right", style="blue")
        table.add_column("Confidence", justify="right", style="red")
        table.add_column("Executed", style="white")
        
        for signal in signals_data[:10]:  # Show last 10 signals
            executed = "✅" if signal.get('executed') else "⏳"
            table.add_row(
                signal.get('timestamp', '')[:16],  # Truncate timestamp
                signal.get('bot_name', ''),
                signal.get('symbol', ''),
                signal.get('action', ''),
                f"${signal.get('strike_price', 0):.2f}",
                f"{signal.get('confidence', 0):.2f}",
                executed
            )
        
        return table
    
    def create_live_data_panel(self) -> Panel:
        """Create live data panel."""
        # Get latest live data
        latest_data = self.tracker.get_latest_performance()
        
        content = Text()
        content.append("📈 Live Market Data\n", style="bold blue")
        
        if latest_data:
            content.append(f"Last Update: {datetime.now().strftime('%H:%M:%S')}\n")
            content.append(f"Active Bots: {len(latest_data)}\n")
            content.append(f"Total Signals: {sum(d.get('total_signals', 0) for d in latest_data)}\n")
        else:
            content.append("No data available\n")
        
        return Panel(content, title="Live Data", border_style="blue")
    
    async def start_live_monitoring(self, refresh_interval: int = 5):
        """Start live monitoring dashboard."""
        self.running = True
        
        with Live(self.create_live_data_panel(), refresh_per_second=1/refresh_interval) as live:
            while self.running:
                try:
                    # Get current performance data
                    performance = self.scheduler.get_all_performance()
                    
                    # Create layout
                    layout = Layout()
                    layout.split_column(
                        Layout(self.create_performance_table(performance), name="performance"),
                        Layout(self.create_live_data_panel(), name="live_data")
                    )
                    
                    # Update display
                    live.update(layout)
                    
                    # Save performance metrics
                    for bot_name, data in performance.items():
                        metrics = PerformanceMetrics(
                            bot_name=bot_name,
                            ai_model=data.get('ai_model', 'N/A'),
                            timestamp=datetime.now(),
                            total_trades=data.get('total_trades', 0),
                            successful_trades=data.get('successful_trades', 0),
                            failed_trades=data.get('failed_trades', 0),
                            total_signals=data.get('total_signals', 0),
                            portfolio_value=data.get('portfolio_value', 1000.0),
                            return_percentage=data.get('return_percentage', 0.0),
                            max_drawdown=data.get('max_drawdown', 0.0),
                            win_rate=data.get('win_rate', 0.0),
                            avg_confidence=data.get('avg_confidence', 0.0),
                            last_trade_time=data.get('last_trade_time'),
                            signals_generated=data.get('signals_generated', 0),
                            errors_count=data.get('errors_count', 0)
                        )
                        self.tracker.save_performance_metrics(metrics)
                    
                    await asyncio.sleep(refresh_interval)
                    
                except KeyboardInterrupt:
                    self.running = False
                    break
                except Exception as e:
                    logger.error(f"Error in live monitoring: {e}")
                    await asyncio.sleep(refresh_interval)
    
    def stop_monitoring(self):
        """Stop live monitoring."""
        self.running = False


class PerformanceAnalyzer:
    """Analyzes performance data and generates reports."""
    
    def __init__(self, tracker: PerformanceTracker):
        self.tracker = tracker
    
    def generate_daily_report(self) -> Dict[str, Any]:
        """Generate daily performance report."""
        # Get today's data
        today = datetime.now().date()
        
        # Get performance metrics
        performance = self.tracker.get_latest_performance()
        
        # Get trading signals
        signals = self.tracker.get_trading_signals(hours=24)
        
        # Calculate summary statistics
        total_signals = sum(d.get('total_signals', 0) for d in performance)
        total_trades = sum(d.get('total_trades', 0) for d in performance)
        avg_return = sum(d.get('return_percentage', 0) for d in performance) / len(performance) if performance else 0
        
        return {
            'date': today,
            'total_bots': len(performance),
            'total_signals': total_signals,
            'total_trades': total_trades,
            'avg_return': avg_return,
            'top_performer': max(performance, key=lambda x: x.get('return_percentage', 0)) if performance else None,
            'signals_breakdown': self._analyze_signals(signals)
        }
    
    def _analyze_signals(self, signals: List[Dict]) -> Dict[str, int]:
        """Analyze signal patterns."""
        breakdown = {
            'buy_call': 0,
            'buy_put': 0,
            'buy_straddle': 0,
            'no_trade': 0,
            'executed': 0,
            'pending': 0
        }
        
        for signal in signals:
            action = signal.get('action', 'no_trade')
            if action in breakdown:
                breakdown[action] += 1
            
            if signal.get('executed'):
                breakdown['executed'] += 1
            else:
                breakdown['pending'] += 1
        
        return breakdown
    
    def export_performance_data(self, filename: str = None) -> str:
        """Export performance data to JSON file."""
        if not filename:
            filename = f"performance_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        # Get all performance data
        performance = self.tracker.get_latest_performance()
        signals = self.tracker.get_trading_signals(hours=168)  # Last week
        
        export_data = {
            'export_time': datetime.now().isoformat(),
            'performance_metrics': performance,
            'trading_signals': signals,
            'daily_report': self.generate_daily_report()
        }
        
        # Save to file
        with open(filename, 'w') as f:
            json.dump(export_data, f, indent=2, default=str)
        
        return filename
