"""
Configuration loader for bot configurations.
"""

import yaml
from typing import List, Dict
from pathlib import Path

from config.settings import BotConfig


class ConfigLoader:
    """Loads bot configurations from YAML files."""
    
    @staticmethod
    def load_bot_configs(config_file: str = "config/bot_configs.yaml") -> List[BotConfig]:
        """Load bot configurations from YAML file."""
        config_path = Path(config_file)
        
        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_file}")
        
        with open(config_path, 'r') as f:
            configs_data = yaml.safe_load(f)
        
        bot_configs = []
        for config_data in configs_data:
            bot_config = BotConfig(**config_data)
            bot_configs.append(bot_config)
        
        return bot_configs
    
    @staticmethod
    def save_bot_configs(bot_configs: List[BotConfig], config_file: str = "config/bot_configs.yaml"):
        """Save bot configurations to YAML file."""
        config_path = Path(config_file)
        config_path.parent.mkdir(exist_ok=True)
        
        configs_data = []
        for bot_config in bot_configs:
            config_data = bot_config.dict()
            configs_data.append(config_data)
        
        with open(config_path, 'w') as f:
            yaml.dump(configs_data, f, default_flow_style=False, indent=2)
    
    @staticmethod
    def create_custom_config(bot_name: str, ai_model: str, strategy: str, 
                           **kwargs) -> BotConfig:
        """Create a custom bot configuration."""
        default_config = {
            'bot_name': bot_name,
            'ai_model': ai_model,
            'strategy': strategy,
            'max_trades_per_day': 3,
            'min_confidence_threshold': 0.7,
            'lookback_days': 30,
            'earnings_window_days': 7
        }
        
        # Update with any provided kwargs
        default_config.update(kwargs)
        
        return BotConfig(**default_config)




