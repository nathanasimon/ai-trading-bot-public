"""
Test suite for the trading bot system.
"""

import pytest
import asyncio
from datetime import datetime, timedelta
from unittest.mock import Mock, patch

from config.settings import TradingConfig, BotConfig
from bots.base_bot import TradeSignal, TradeType, TradeAction
from bots.earnings_bot import EarningsTradingBot
from utils.data_collector import DataCollector, EarningsAnalyzer
from utils.ai_decision_engine import AIDecisionEngine


class TestTradingConfig:
    """Test trading configuration."""
    
    def test_config_creation(self):
        """Test configuration creation."""
        config = TradingConfig(
            alpaca_api_key="test_key",
            alpaca_secret_key="test_secret"
        )
        
        assert config.alpaca_api_key == "test_key"
        assert config.alpaca_secret_key == "test_secret"
        assert config.initial_capital == 1000.0
        assert config.target_stocks == ["TSMC", "ASML", "JNJ"]
    
    def test_config_from_env(self):
        """Test configuration from environment."""
        with patch.dict('os.environ', {
            'ALPACA_API_KEY': 'env_key',
            'ALPACA_SECRET_KEY': 'env_secret',
            'INITIAL_CAPITAL': '2000'
        }):
            config = TradingConfig.from_env()
            assert config.alpaca_api_key == "env_key"
            assert config.alpaca_secret_key == "env_secret"
            assert config.initial_capital == 2000.0


class TestBotConfig:
    """Test bot configuration."""
    
    def test_bot_config_creation(self):
        """Test bot configuration creation."""
        config = BotConfig(
            bot_name="TestBot",
            ai_model="claude-3-sonnet-20240229",
            strategy="test_strategy"
        )
        
        assert config.bot_name == "TestBot"
        assert config.ai_model == "claude-3-sonnet-20240229"
        assert config.strategy == "test_strategy"
        assert config.max_trades_per_day == 5
        assert config.min_confidence_threshold == 0.7


class TestTradeSignal:
    """Test trade signal functionality."""
    
    def test_trade_signal_creation(self):
        """Test trade signal creation."""
        signal = TradeSignal(
            symbol="TSMC",
            trade_type=TradeType.CALL,
            action=TradeAction.BUY,
            strike_price=150.0,
            expiration_date="2024-01-19",
            quantity=2,
            confidence=0.8,
            reasoning="Test reasoning",
            timestamp=datetime.now()
        )
        
        assert signal.symbol == "TSMC"
        assert signal.trade_type == TradeType.CALL
        assert signal.action == TradeAction.BUY
        assert signal.strike_price == 150.0
        assert signal.quantity == 2
        assert signal.confidence == 0.8


class TestEarningsAnalyzer:
    """Test earnings analyzer functionality."""
    
    def test_analyze_earnings_impact(self):
        """Test earnings impact analysis."""
        earnings_data = {
            'earnings_estimate': 1.50,
            'earnings_actual': 1.65
        }
        
        stock_data = {
            'current_price': 150.0,
            'previous_close': 145.0
        }
        
        analysis = EarningsAnalyzer.analyze_earnings_impact(earnings_data, stock_data)
        
        assert analysis['current_price'] == 150.0
        assert analysis['price_change'] == 5.0
        assert analysis['price_change_pct'] == pytest.approx(3.45, rel=1e-2)
        assert analysis['earnings_surprise'] == pytest.approx(10.0, rel=1e-2)
        assert analysis['volatility_expected'] == True
    
    def test_get_earnings_play_options(self):
        """Test earnings play options analysis."""
        import pandas as pd
        
        # Create mock options chain
        options_data = {
            'strike': [145, 150, 155],
            'volume': [100, 200, 150],
            'openInterest': [1000, 2000, 1500]
        }
        options_chain = pd.DataFrame(options_data)
        
        analysis = EarningsAnalyzer.get_earnings_play_options(
            options_chain, 150.0, "2024-01-19"
        )
        
        assert 'at_the_money_options' in analysis
        assert 'liquid_options' in analysis
        assert 'days_to_expiration' in analysis
        assert 'recommended_strikes' in analysis


@pytest.mark.asyncio
class TestEarningsTradingBot:
    """Test earnings trading bot functionality."""
    
    @pytest.fixture
    def mock_config(self):
        """Create mock configuration."""
        trading_config = TradingConfig(
            alpaca_api_key="test_key",
            alpaca_secret_key="test_secret"
        )
        
        bot_config = BotConfig(
            bot_name="TestBot",
            ai_model="claude-3-sonnet-20240229",
            strategy="test_strategy"
        )
        
        return trading_config, bot_config
    
    @pytest.fixture
    def mock_bot(self, mock_config):
        """Create mock bot."""
        trading_config, bot_config = mock_config
        return EarningsTradingBot(trading_config, bot_config)
    
    async def test_bot_initialization(self, mock_bot):
        """Test bot initialization."""
        assert mock_bot.portfolio_value == 1000.0
        assert mock_bot.bot_config.bot_name == "TestBot"
        assert len(mock_bot.positions) == 0
        assert len(mock_bot.trade_history) == 0
    
    async def test_can_trade(self, mock_bot):
        """Test trade permission logic."""
        # Should be able to trade initially
        assert await mock_bot.can_trade() == True
        
        # Mock daily trades to exceed limit
        mock_bot.daily_trades = mock_bot.bot_config.max_trades_per_day
        assert await mock_bot.can_trade() == False
    
    async def test_calculate_position_size(self, mock_bot):
        """Test position size calculation."""
        signal = TradeSignal(
            symbol="TSMC",
            trade_type=TradeType.CALL,
            action=TradeAction.BUY,
            strike_price=150.0,
            expiration_date="2024-01-19",
            quantity=5,
            confidence=0.8,
            reasoning="Test",
            timestamp=datetime.now()
        )
        
        position_size = await mock_bot.calculate_position_size(signal)
        assert position_size > 0
        assert position_size <= signal.quantity


@pytest.mark.asyncio
class TestAIDecisionEngine:
    """Test AI decision engine functionality."""
    
    @pytest.fixture
    def mock_engine(self):
        """Create mock AI decision engine."""
        return AIDecisionEngine(
            openai_api_key="test_key",
            anthropic_api_key="test_key"
        )
    
    def test_parse_ai_response(self, mock_engine):
        """Test AI response parsing."""
        mock_response = '''
        {
            "decisions": [
                {
                    "action": "buy_call",
                    "strike_price": 150.0,
                    "expiration_date": "2024-01-19",
                    "quantity": 2,
                    "confidence": 0.75,
                    "reasoning": "Strong earnings beat expected",
                    "risk_assessment": "Moderate risk",
                    "expected_move": 5.2,
                    "time_horizon": "pre_earnings"
                }
            ]
        }
        '''
        
        decisions = mock_engine._parse_ai_response(mock_response, "TSMC")
        
        assert len(decisions) == 1
        decision = decisions[0]
        assert decision.symbol == "TSMC"
        assert decision.action == "buy_call"
        assert decision.strike_price == 150.0
        assert decision.confidence == 0.75
    
    def test_convert_to_trade_signals(self, mock_engine):
        """Test conversion to trade signals."""
        from utils.ai_decision_engine import AIDecision
        
        decision = AIDecision(
            symbol="TSMC",
            action="buy_call",
            strike_price=150.0,
            expiration_date="2024-01-19",
            quantity=2,
            confidence=0.75,
            reasoning="Test reasoning",
            risk_assessment="Moderate risk",
            expected_move=5.2,
            time_horizon="pre_earnings"
        )
        
        signals = mock_engine.convert_to_trade_signals([decision])
        
        assert len(signals) == 1
        signal = signals[0]
        assert signal.symbol == "TSMC"
        assert signal.trade_type == TradeType.CALL
        assert signal.action == TradeAction.BUY
        assert signal.strike_price == 150.0


if __name__ == "__main__":
    pytest.main([__file__])




