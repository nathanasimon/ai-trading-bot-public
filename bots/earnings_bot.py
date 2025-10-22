"""
Concrete implementation of an AI-powered earnings trading bot.
"""

import asyncio
from datetime import datetime
from typing import Dict, List

from loguru import logger
import pandas as pd

from bots.base_bot import BaseTradingBot, TradeSignal
from config.settings import TradingConfig, BotConfig
from utils.ai_decision_engine import AIDecisionEngine
from utils.data_collector import DataCollector


class EarningsTradingBot(BaseTradingBot):
    """AI-powered general trading bot with complete autonomy."""
    
    def __init__(self, config: TradingConfig, bot_config: BotConfig):
        super().__init__(config, bot_config)
        self.ai_engine = AIDecisionEngine(
            openrouter_api_key=config.openrouter_api_key
        )
        self.data_collector = DataCollector()
    
    async def analyze_market(self, symbol: str) -> List[TradeSignal]:
        """Analyze market conditions and generate trading signals using AI."""
        try:
            logger.info(f"Analyzing market for {symbol} using {self.bot_config.ai_model}")
            
            # Get AI trading signals - AI decides everything
            signals = await self.ai_engine.get_trading_signals(symbol, self.bot_config.ai_model)
            
            # Save signals to performance tracker
            if hasattr(self, 'performance_tracker'):
                for signal in signals:
                    self.performance_tracker.save_trading_signal(
                        bot_name=self.bot_config.bot_name,
                        symbol=symbol,
                        action=signal.trade_type.value,
                        strike_price=signal.strike_price,
                        confidence=signal.confidence,
                        reasoning=getattr(signal, 'reasoning', '')
                    )
            
            # AI has already decided everything - no filtering needed
            logger.info(f"Generated {len(signals)} trading signals for {symbol}")
            return signals
            
        except Exception as e:
            logger.error(f"Error analyzing market for {symbol}: {e}")
            return []
    
    async def get_earnings_data(self, symbol: str) -> Dict:
        """Get earnings data for a symbol."""
        try:
            async with self.data_collector as collector:
                return await collector.get_earnings_data(symbol)
        except Exception as e:
            logger.error(f"Error getting earnings data for {symbol}: {e}")
            return {}
    
    async def get_options_chain(self, symbol: str, expiration_date: str) -> pd.DataFrame:
        """Get options chain for a symbol and expiration date."""
        try:
            async with self.data_collector as collector:
                return await collector.get_options_chain(symbol, expiration_date)
        except Exception as e:
            logger.error(f"Error getting options chain for {symbol}: {e}")
            return pd.DataFrame()
    
    async def run_earnings_analysis(self, symbol: str) -> Dict:
        """Run comprehensive earnings analysis for a symbol."""
        try:
            async with self.data_collector as collector:
                # Get comprehensive data
                data = await collector.get_comprehensive_data(symbol)
                
                # Analyze earnings impact
                from utils.data_collector import EarningsAnalyzer
                earnings_analysis = EarningsAnalyzer.analyze_earnings_impact(
                    data.get('earnings_data', {}),
                    data.get('stock_data', {})
                )
                
                # Get options analysis
                options_analysis = EarningsAnalyzer.get_earnings_play_options(
                    data.get('options_chain', pd.DataFrame()),
                    data.get('stock_data', {}).get('current_price', 0),
                    data.get('earnings_data', {}).get('next_earnings_date', '')
                )
                
                return {
                    'symbol': symbol,
                    'data': data,
                    'earnings_analysis': earnings_analysis,
                    'options_analysis': options_analysis,
                    'analysis_timestamp': datetime.now()
                }
                
        except Exception as e:
            logger.error(f"Error in earnings analysis for {symbol}: {e}")
            return {}
    
    async def should_trade_pre_earnings(self, symbol: str) -> bool:
        """Determine if we should trade before earnings."""
        try:
            earnings_data = await self.get_earnings_data(symbol)
            earnings_date = earnings_data.get('next_earnings_date')
            
            if not earnings_date:
                return False
            
            # Check if earnings are within the trading window
            from datetime import datetime, timedelta
            earnings_dt = datetime.strptime(earnings_date, '%Y-%m-%d')
            days_to_earnings = (earnings_dt - datetime.now()).days
            
            # Trade if earnings are within 7 days
            return 0 <= days_to_earnings <= self.bot_config.earnings_window_days
            
        except Exception as e:
            logger.error(f"Error checking pre-earnings condition for {symbol}: {e}")
            return False
    
    async def should_trade_post_earnings(self, symbol: str) -> bool:
        """Determine if we should trade after earnings."""
        try:
            earnings_data = await self.get_earnings_data(symbol)
            earnings_date = earnings_data.get('next_earnings_date')
            
            if not earnings_date:
                return False
            
            # Check if earnings just happened
            from datetime import datetime, timedelta
            earnings_dt = datetime.strptime(earnings_date, '%Y-%m-%d')
            days_since_earnings = (datetime.now() - earnings_dt).days
            
            # Trade if earnings were within the last 3 days
            return 0 <= days_since_earnings <= 3
            
        except Exception as e:
            logger.error(f"Error checking post-earnings condition for {symbol}: {e}")
            return False
    
    async def run_pre_earnings_session(self) -> List[TradeSignal]:
        """Run general market analysis session."""
        logger.info(f"Starting market analysis session for {self.bot_config.bot_name}")
        
        all_signals = []
        # Let AI choose stocks dynamically
        default_stocks = ["AAPL", "TSLA", "NVDA", "MSFT", "GOOGL"]
        
        for symbol in default_stocks:
            signals = await self.analyze_market(symbol)
            all_signals.extend(signals)
        
        return all_signals
    
    async def run_post_earnings_session(self) -> List[TradeSignal]:
        """Run general trading session."""
        logger.info(f"Starting trading session for {self.bot_config.bot_name}")
        
        all_signals = []
        # Let AI choose stocks dynamically
        default_stocks = ["AAPL", "TSLA", "NVDA", "MSFT", "GOOGL"]
        
        for symbol in default_stocks:
            signals = await self.analyze_market(symbol)
            all_signals.extend(signals)
        
        return all_signals
    
    def get_bot_summary(self) -> Dict:
        """Get comprehensive bot summary."""
        performance = self.get_performance_summary()
        
        return {
            **performance,
            'bot_config': {
                'name': self.bot_config.bot_name,
                'ai_model': self.bot_config.ai_model,
                'strategy': self.bot_config.strategy,
                'max_trades_per_day': self.bot_config.max_trades_per_day,
                'min_confidence_threshold': self.bot_config.min_confidence_threshold
            },
            'trading_config': {
                'initial_capital': self.config.initial_capital,
                'ai_autonomy': 'Complete - AI decides everything'
            },
            'current_positions': len(self.positions),
            'total_trade_history': len(self.trade_history)
        }



