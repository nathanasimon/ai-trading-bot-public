"""
Performance monitoring and analytics utilities.
"""

import json
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from pathlib import Path

from loguru import logger


class PerformanceMonitor:
    """Monitors and analyzes trading bot performance."""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        self.performance_file = self.data_dir / "performance_history.json"
        self.trades_file = self.data_dir / "trades_history.json"
        
        # Load existing data
        self.performance_history = self._load_performance_history()
        self.trades_history = self._load_trades_history()
    
    def _load_performance_history(self) -> List[Dict]:
        """Load performance history from file."""
        try:
            if self.performance_file.exists():
                with open(self.performance_file, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Error loading performance history: {e}")
        return []
    
    def _load_trades_history(self) -> List[Dict]:
        """Load trades history from file."""
        try:
            if self.trades_file.exists():
                with open(self.trades_file, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Error loading trades history: {e}")
        return []
    
    def _save_performance_history(self):
        """Save performance history to file."""
        try:
            with open(self.performance_file, 'w') as f:
                json.dump(self.performance_history, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Error saving performance history: {e}")
    
    def _save_trades_history(self):
        """Save trades history to file."""
        try:
            with open(self.trades_file, 'w') as f:
                json.dump(self.trades_history, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Error saving trades history: {e}")
    
    def record_performance(self, bot_name: str, performance_data: Dict):
        """Record performance data for a bot."""
        record = {
            'bot_name': bot_name,
            'timestamp': datetime.now(),
            'performance': performance_data
        }
        
        self.performance_history.append(record)
        self._save_performance_history()
        
        logger.info(f"Recorded performance for {bot_name}")
    
    def record_trade(self, bot_name: str, trade_data: Dict):
        """Record trade data."""
        record = {
            'bot_name': bot_name,
            'timestamp': datetime.now(),
            'trade': trade_data
        }
        
        self.trades_history.append(record)
        self._save_trades_history()
        
        logger.info(f"Recorded trade for {bot_name}")
    
    def get_bot_performance_summary(self, bot_name: str, days: int = 30) -> Dict:
        """Get performance summary for a specific bot."""
        cutoff_date = datetime.now() - timedelta(days=days)
        
        bot_performance = [
            p for p in self.performance_history
            if p['bot_name'] == bot_name and p['timestamp'] >= cutoff_date
        ]
        
        if not bot_performance:
            return {}
        
        # Calculate metrics
        total_trades = len(bot_performance)
        successful_trades = len([p for p in bot_performance if p['performance'].get('success_rate', 0) > 0.5])
        
        portfolio_values = [p['performance'].get('portfolio_value', 0) for p in bot_performance]
        returns = [p['performance'].get('return_pct', 0) for p in bot_performance]
        
        return {
            'bot_name': bot_name,
            'period_days': days,
            'total_records': total_trades,
            'avg_portfolio_value': sum(portfolio_values) / len(portfolio_values) if portfolio_values else 0,
            'avg_return_pct': sum(returns) / len(returns) if returns else 0,
            'max_return_pct': max(returns) if returns else 0,
            'min_return_pct': min(returns) if returns else 0,
            'success_rate': successful_trades / total_trades if total_trades > 0 else 0
        }
    
    def get_comparative_analysis(self, days: int = 30) -> Dict:
        """Get comparative analysis of all bots."""
        bot_names = list(set(p['bot_name'] for p in self.performance_history))
        
        analysis = {}
        for bot_name in bot_names:
            analysis[bot_name] = self.get_bot_performance_summary(bot_name, days)
        
        # Calculate rankings
        sorted_by_return = sorted(analysis.items(), key=lambda x: x[1].get('avg_return_pct', 0), reverse=True)
        sorted_by_success = sorted(analysis.items(), key=lambda x: x[1].get('success_rate', 0), reverse=True)
        
        return {
            'analysis': analysis,
            'rankings': {
                'by_return': [name for name, _ in sorted_by_return],
                'by_success_rate': [name for name, _ in sorted_by_success]
            },
            'period_days': days,
            'analysis_timestamp': datetime.now()
        }
    
    def export_to_csv(self, filename: Optional[str] = None) -> str:
        """Export performance data to CSV."""
        if not filename:
            filename = f"performance_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        filepath = self.data_dir / filename
        
        # Convert to DataFrame
        df_data = []
        for record in self.performance_history:
            row = {
                'timestamp': record['timestamp'],
                'bot_name': record['bot_name'],
                **record['performance']
            }
            df_data.append(row)
        
        df = pd.DataFrame(df_data)
        df.to_csv(filepath, index=False)
        
        logger.info(f"Performance data exported to {filepath}")
        return str(filepath)
    
    def generate_report(self, days: int = 30) -> str:
        """Generate a comprehensive performance report."""
        analysis = self.get_comparative_analysis(days)
        
        report = f"""
# Trading Bot Performance Report
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Period: Last {days} days

## Summary
Total Bots Analyzed: {len(analysis['analysis'])}
Analysis Period: {days} days

## Rankings

### By Average Return
"""
        
        for i, bot_name in enumerate(analysis['rankings']['by_return'], 1):
            bot_data = analysis['analysis'][bot_name]
            report += f"{i}. {bot_name}: {bot_data.get('avg_return_pct', 0):.2f}%\n"
        
        report += "\n### By Success Rate\n"
        
        for i, bot_name in enumerate(analysis['rankings']['by_success_rate'], 1):
            bot_data = analysis['analysis'][bot_name]
            report += f"{i}. {bot_name}: {bot_data.get('success_rate', 0):.2f}\n"
        
        report += "\n## Detailed Analysis\n"
        
        for bot_name, data in analysis['analysis'].items():
            report += f"""
### {bot_name}
- Average Portfolio Value: ${data.get('avg_portfolio_value', 0):.2f}
- Average Return: {data.get('avg_return_pct', 0):.2f}%
- Max Return: {data.get('max_return_pct', 0):.2f}%
- Min Return: {data.get('min_return_pct', 0):.2f}%
- Success Rate: {data.get('success_rate', 0):.2f}
- Total Records: {data.get('total_records', 0)}
"""
        
        return report


class RiskManager:
    """Manages risk for trading operations."""
    
    def __init__(self, max_daily_loss: float = 0.05, max_position_size: float = 0.1):
        self.max_daily_loss = max_daily_loss
        self.max_position_size = max_position_size
        self.daily_pnl = 0.0
        self.last_reset_date = datetime.now().date()
    
    def can_trade(self, portfolio_value: float, trade_value: float) -> bool:
        """Check if a trade is allowed based on risk parameters."""
        # Reset daily P&L if new day
        if datetime.now().date() != self.last_reset_date:
            self.daily_pnl = 0.0
            self.last_reset_date = datetime.now().date()
        
        # Check daily loss limit
        if self.daily_pnl < -portfolio_value * self.max_daily_loss:
            logger.warning("Daily loss limit reached")
            return False
        
        # Check position size limit
        if trade_value > portfolio_value * self.max_position_size:
            logger.warning("Position size limit exceeded")
            return False
        
        return True
    
    def update_pnl(self, pnl: float):
        """Update daily P&L."""
        self.daily_pnl += pnl
        logger.info(f"Updated daily P&L: {self.daily_pnl:.2f}")
    
    def get_risk_status(self) -> Dict:
        """Get current risk status."""
        return {
            'daily_pnl': self.daily_pnl,
            'max_daily_loss': self.max_daily_loss,
            'max_position_size': self.max_position_size,
            'can_trade': self.daily_pnl >= -self.max_daily_loss,
            'last_reset_date': self.last_reset_date
        }




