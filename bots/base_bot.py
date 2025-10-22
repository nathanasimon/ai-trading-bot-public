"""
Base trading bot class with common functionality.
"""

import asyncio
from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

from loguru import logger
import pandas as pd

from config.settings import TradingConfig, BotConfig


class TradeType(Enum):
    """Types of trades."""
    CALL = "call"
    PUT = "put"
    STRADDLE = "straddle"
    STRANGLE = "strangle"


class TradeAction(Enum):
    """Trade actions."""
    BUY = "buy"
    SELL = "sell"


@dataclass
class TradeSignal:
    """Represents a trading signal."""
    symbol: str
    trade_type: TradeType
    action: TradeAction
    strike_price: float
    expiration_date: str
    quantity: int
    confidence: float
    reasoning: str
    timestamp: datetime


@dataclass
class TradeResult:
    """Represents the result of a trade."""
    signal: TradeSignal
    executed: bool
    execution_price: Optional[float] = None
    execution_time: Optional[datetime] = None
    error_message: Optional[str] = None
    profit_loss: Optional[float] = None


class BaseTradingBot(ABC):
    """Base class for all trading bots."""
    
    def __init__(self, config: TradingConfig, bot_config: BotConfig):
        self.config = config
        self.bot_config = bot_config
        self.portfolio_value = config.initial_capital
        self.positions: Dict[str, List[TradeResult]] = {}
        self.trade_history: List[TradeResult] = []
        self.daily_trades = 0
        self.last_trade_date = None
        
        # Setup logging
        logger.add(
            config.log_file,
            level=config.log_level,
            rotation="1 day",
            retention="30 days"
        )
        
        logger.info(f"Initialized {self.bot_config.bot_name} with ${self.portfolio_value}")
    
    @abstractmethod
    async def analyze_market(self, symbol: str) -> List[TradeSignal]:
        """Analyze market conditions and generate trading signals."""
        pass
    
    @abstractmethod
    async def get_earnings_data(self, symbol: str) -> Dict:
        """Get earnings data for a symbol."""
        pass
    
    @abstractmethod
    async def get_options_chain(self, symbol: str, expiration_date: str) -> pd.DataFrame:
        """Get options chain for a symbol and expiration date."""
        pass
    
    async def can_trade(self) -> bool:
        """Check if the bot can trade - AI decides everything."""
        # AI has complete freedom - no daily limits
        return True
    
    async def calculate_position_size(self, signal: TradeSignal) -> int:
        """Let AI decide position size - no constraints."""
        # AI has already decided the quantity in the signal
        # We trust the AI's decision completely
        return signal.quantity
    
    async def execute_trade(self, signal: TradeSignal) -> TradeResult:
        """Execute a trade signal."""
        try:
            # AI has already decided everything - no constraints
            actual_quantity = await self.calculate_position_size(signal)
            if actual_quantity == 0:
                return TradeResult(
                    signal=signal,
                    executed=False,
                    error_message="AI decided not to trade"
                )
            
            # Update signal with actual quantity
            signal.quantity = actual_quantity
            
            # Simulate trade execution (replace with actual API call)
            execution_price = await self._simulate_execution(signal)
            
            result = TradeResult(
                signal=signal,
                executed=True,
                execution_price=execution_price,
                execution_time=datetime.now()
            )
            
            # Update portfolio tracking
            self._update_portfolio(result)
            self.trade_history.append(result)
            self.daily_trades += 1
            
            logger.info(f"Executed trade: {signal.symbol} {signal.trade_type.value} "
                       f"strike {signal.strike_price} qty {signal.quantity}")
            
            return result
            
        except Exception as e:
            logger.error(f"Trade execution failed: {e}")
            return TradeResult(
                signal=signal,
                executed=False,
                error_message=str(e)
            )
    
    async def _simulate_execution(self, signal: TradeSignal) -> float:
        """Simulate trade execution (replace with actual API)."""
        # This is a placeholder - replace with actual Alpaca API call
        base_price = signal.strike_price * 0.1
        return base_price * (0.95 + (signal.confidence - 0.5) * 0.1)
    
    def _update_portfolio(self, result: TradeResult):
        """Update portfolio tracking."""
        if result.executed and result.execution_price:
            cost = result.execution_price * result.signal.quantity
            
            if result.signal.action == TradeAction.BUY:
                self.portfolio_value -= cost
            else:
                self.portfolio_value += cost
            
            # Track positions
            symbol = result.signal.symbol
            if symbol not in self.positions:
                self.positions[symbol] = []
            self.positions[symbol].append(result)
    
    async def run_trading_session(self) -> List[TradeResult]:
        """Run a complete trading session."""
        results = []
        
        logger.info(f"Starting trading session for {self.bot_config.bot_name}")
        
        # Let AI choose stocks dynamically - analyze market for any stocks AI wants
        # For now, we'll use a default set but AI can choose any stocks in its analysis
        default_stocks = ["AAPL", "TSLA", "NVDA", "MSFT", "GOOGL"]  # AI can choose from these or any others
        
        for symbol in default_stocks:
            try:
                signals = await self.analyze_market(symbol)
                
                for signal in signals:
                    # AI has already decided everything - no constraints
                    result = await self.execute_trade(signal)
                    results.append(result)
                    
            except Exception as e:
                logger.error(f"Error processing {symbol}: {e}")
        
        logger.info(f"Trading session completed. Executed {len([r for r in results if r.executed])} trades")
        return results
    
    def get_performance_summary(self) -> Dict:
        """Get performance summary."""
        total_trades = len(self.trade_history)
        successful_trades = len([t for t in self.trade_history if t.executed])
        
        total_pnl = sum(t.profit_loss or 0 for t in self.trade_history)
        
        return {
            "bot_name": self.bot_config.bot_name,
            "total_trades": total_trades,
            "successful_trades": successful_trades,
            "success_rate": successful_trades / total_trades if total_trades > 0 else 0,
            "total_pnl": total_pnl,
            "portfolio_value": self.portfolio_value,
            "return_pct": (self.portfolio_value - self.config.initial_capital) / self.config.initial_capital * 100
        }



