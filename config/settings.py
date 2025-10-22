"""
Configuration management for the trading bot system.
"""

import os
from typing import List, Optional
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class TradingConfig(BaseModel):
    """Configuration for trading parameters."""
    
    # API Configuration
    alpaca_api_key: str = Field(..., description="Alpaca API key")
    alpaca_secret_key: str = Field(..., description="Alpaca secret key")
    alpaca_base_url: str = Field(default="https://paper-api.alpaca.markets", description="Alpaca base URL")
    
    # AI API Configuration - OpenRouter for all models
    openrouter_api_key: str = Field(..., description="OpenRouter API key for all AI models")
    
    # Trading Parameters - Let AI decide everything
    initial_capital: float = Field(default=1000.0, description="Initial trading capital")
    
    # Trading Schedule
    pre_close_minutes: int = Field(default=30, description="Minutes before close to trade")
    post_open_minutes: int = Field(default=30, description="Minutes after open to trade")
    
    # Logging
    log_level: str = Field(default="INFO", description="Logging level")
    log_file: str = Field(default="logs/trading_bot.log", description="Log file path")
    
    @classmethod
    def from_env(cls) -> "TradingConfig":
        """Create configuration from environment variables."""
        return cls(
            alpaca_api_key=os.getenv("ALPACA_API_KEY", ""),
            alpaca_secret_key=os.getenv("ALPACA_SECRET_KEY", ""),
            alpaca_base_url=os.getenv("ALPACA_BASE_URL", "https://paper-api.alpaca.markets"),
            openrouter_api_key=os.getenv("OPENROUTER_API_KEY", ""),
            initial_capital=float(os.getenv("INITIAL_CAPITAL", "1000")),
            pre_close_minutes=int(os.getenv("PRE_CLOSE_MINUTES", "30")),
            post_open_minutes=int(os.getenv("POST_OPEN_MINUTES", "30")),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            log_file=os.getenv("LOG_FILE", "logs/trading_bot.log"),
        )


class BotConfig(BaseModel):
    """Configuration for individual bot instances."""
    
    bot_name: str = Field(..., description="Name of the bot")
    ai_model: str = Field(..., description="OpenRouter AI model to use (e.g., 'anthropic/claude-3-sonnet', 'openai/gpt-4')")
    strategy: str = Field(..., description="Trading strategy name")
    
    # Let AI decide everything - no constraints
    def __str__(self) -> str:
        return f"{self.bot_name} ({self.ai_model}) - {self.strategy}"



