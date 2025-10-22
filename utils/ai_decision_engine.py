"""
AI-powered decision engine for options trading based on earnings analysis.
"""

import asyncio
import json
import httpx
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

from loguru import logger
import pandas as pd

from bots.base_bot import TradeSignal, TradeType, TradeAction
from utils.data_collector import DataCollector, EarningsAnalyzer


@dataclass
class AIDecision:
    """Represents an AI trading decision."""
    symbol: str
    action: str  # "buy_call", "buy_put", "buy_straddle", "no_trade"
    strike_price: float
    expiration_date: str
    quantity: int
    confidence: float
    reasoning: str
    risk_assessment: str
    expected_move: float  # Expected percentage move
    time_horizon: str  # "pre_earnings", "post_earnings"


class AIDecisionEngine:
    """AI-powered decision engine for options trading using OpenRouter."""
    
    def __init__(self, openrouter_api_key: str):
        self.openrouter_api_key = openrouter_api_key
        self.data_collector = DataCollector()
        self.base_url = "https://openrouter.ai/api/v1"
    
    async def analyze_and_decide(self, symbol: str, model: str = "anthropic/claude-3-sonnet") -> List[AIDecision]:
        """Analyze market data and make trading decisions."""
        try:
            async with self.data_collector as collector:
                # Gather comprehensive data
                data = await collector.get_comprehensive_data(symbol)
                
                if not data or not data.get('stock_data'):
                    logger.warning(f"No data available for {symbol}")
                    return []
                
                # Analyze earnings impact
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
                
                # Create AI prompt
                prompt = self._create_analysis_prompt(symbol, data, earnings_analysis, options_analysis)
                
                # Get AI decision
                ai_response = await self._get_ai_decision(prompt, model)
                
                # Parse AI response into decisions
                decisions = self._parse_ai_response(ai_response, symbol)
                
                return decisions
                
        except Exception as e:
            logger.error(f"Error in AI analysis for {symbol}: {e}")
            return []
    
    def _create_analysis_prompt(self, symbol: str, data: Dict, earnings_analysis: Dict, 
                              options_analysis: Dict) -> str:
        """Create a comprehensive prompt for AI analysis."""
        
        stock_data = data.get('stock_data', {})
        earnings_data = data.get('earnings_data', {})
        news = data.get('news', [])
        recommendations = data.get('recommendations', {})
        
        prompt = f"""
You are an expert stock trader with complete autonomy. Analyze the following data for {symbol} and provide trading recommendations.

STOCK DATA:
- Current Price: ${stock_data.get('current_price', 0):.2f}
- Previous Close: ${stock_data.get('previous_close', 0):.2f}
- Market Cap: ${stock_data.get('market_cap', 0):,}
- Volume: {stock_data.get('volume', 0):,}
- P/E Ratio: {stock_data.get('pe_ratio', 0):.2f}
- Beta: {stock_data.get('beta', 0):.2f}

RECENT NEWS:
"""
        
        for article in news[:5]:  # Top 5 news articles
            prompt += f"- {article.get('title', '')}: {article.get('summary', '')[:200]}...\n"
        
        if recommendations:
            prompt += f"""
ANALYST RECOMMENDATIONS:
- Recommendation: {recommendations.get('recommendation', 'N/A')}
- Target Price: ${recommendations.get('target_price', 0):.2f}
- Firm: {recommendations.get('firm', 'N/A')}
"""
        
        prompt += f"""
TRADING CONTEXT:
- Budget: $1000
- You have complete freedom to decide:
  * Which stocks to trade (not limited to {symbol})
  * Position sizes (no maximum limits)
  * Risk tolerance (you decide what's appropriate)
  * Number of trades (no daily limits)
  * Strategy (momentum, value, growth, technical, fundamental, etc.)

INSTRUCTIONS:
Analyze this data and provide trading recommendations. You have complete autonomy to:
1. Choose any stocks you want to trade (not just {symbol})
2. Decide position sizes based on your analysis
3. Set your own risk parameters
4. Choose any trading strategy you think is best
5. Make as many trades as you think appropriate

Consider all trading strategies:
- Momentum trading
- Value investing
- Growth investing
- Technical analysis
- Fundamental analysis
- Swing trading
- Day trading
- Options strategies
- Any other approach you think is profitable

Format your response as JSON:
{{
    "decisions": [
        {{
            "symbol": "STOCK_SYMBOL",
            "action": "buy_call|buy_put|buy_straddle|no_trade",
            "strike_price": 150.0,
            "expiration_date": "2024-01-19",
            "quantity": 2,
            "confidence": 0.75,
            "reasoning": "Strong momentum expected based on...",
            "risk_assessment": "Moderate risk due to...",
            "expected_move": 5.2,
            "time_horizon": "short_term|medium_term|long_term"
        }}
    ]
}}

IMPORTANT: Return ONLY valid JSON. Do not include any text before or after the JSON. Do not use markdown formatting or code blocks.
"""
        
        return prompt
    
    async def _get_ai_decision(self, prompt: str, model: str) -> str:
        """Get AI decision using OpenRouter API."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.openrouter_api_key}",
                        "Content-Type": "application/json",
                        "HTTP-Referer": "https://trading-bot.local",
                        "X-Title": "AI Trading Bot"
                    },
                    json={
                        "model": model,
                        "messages": [{"role": "user", "content": prompt}],
                        "max_tokens": 2000,
                        "temperature": 0.3
                    },
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return data["choices"][0]["message"]["content"]
                else:
                    logger.error(f"OpenRouter API error: {response.status_code} - {response.text}")
                    return "{}"
                    
        except Exception as e:
            logger.error(f"Error getting AI decision from OpenRouter: {e}")
            return "{}"
    
    def _parse_ai_response(self, response: str, symbol: str) -> List[AIDecision]:
        """Parse AI response into AIDecision objects."""
        try:
            # Extract JSON from response - look for multiple possible patterns
            json_str = self._extract_json_from_response(response)
            
            if not json_str:
                logger.warning("No JSON found in AI response")
                return []
            
            data = json.loads(json_str)
            
            decisions = []
            for decision_data in data.get('decisions', []):
                try:
                    decision = AIDecision(
                        symbol=symbol,
                        action=decision_data.get('action', 'no_trade'),
                        strike_price=self._safe_float(decision_data.get('strike_price', 0)),
                        expiration_date=decision_data.get('expiration_date', ''),
                        quantity=self._safe_int(decision_data.get('quantity', 0)),
                        confidence=self._safe_float(decision_data.get('confidence', 0)),
                        reasoning=decision_data.get('reasoning', ''),
                        risk_assessment=decision_data.get('risk_assessment', ''),
                        expected_move=self._safe_float(decision_data.get('expected_move', 0)),
                        time_horizon=decision_data.get('time_horizon', 'short_term')
                    )
                    decisions.append(decision)
                except Exception as e:
                    logger.warning(f"Error parsing individual decision: {e}")
                    continue
            
            return decisions
            
        except Exception as e:
            logger.error(f"Error parsing AI response: {e}")
            return []
    
    def _extract_json_from_response(self, response: str) -> str:
        """Extract JSON from AI response, handling various formats."""
        # Try to find JSON object
        start_idx = response.find('{')
        end_idx = response.rfind('}') + 1
        
        if start_idx != -1 and end_idx > start_idx:
            json_str = response[start_idx:end_idx]
            return json_str
        
        # Try to find JSON array
        start_idx = response.find('[')
        end_idx = response.rfind(']') + 1
        
        if start_idx != -1 and end_idx > start_idx:
            json_str = response[start_idx:end_idx]
            # Wrap in decisions object
            return f'{{"decisions": {json_str}}}'
        
        # Try to extract from code blocks
        if '```json' in response:
            start_idx = response.find('```json') + 7
            end_idx = response.find('```', start_idx)
            if end_idx != -1:
                return response[start_idx:end_idx].strip()
        
        return ""
    
    def _safe_float(self, value) -> float:
        """Safely convert value to float."""
        if value is None:
            return 0.0
        try:
            return float(value)
        except (ValueError, TypeError):
            return 0.0
    
    def _safe_int(self, value) -> int:
        """Safely convert value to int."""
        if value is None:
            return 0
        try:
            return int(value)
        except (ValueError, TypeError):
            return 0
    
    def convert_to_trade_signals(self, decisions: List[AIDecision]) -> List[TradeSignal]:
        """Convert AI decisions to trade signals."""
        signals = []
        
        for decision in decisions:
            if decision.action == "no_trade":
                continue
            
            # Map action to trade type
            trade_type_map = {
                "buy_call": TradeType.CALL,
                "buy_put": TradeType.PUT,
                "buy_straddle": TradeType.STRADDLE,
                "buy_strangle": TradeType.STRANGLE
            }
            
            trade_type = trade_type_map.get(decision.action, TradeType.CALL)
            
            signal = TradeSignal(
                symbol=decision.symbol,
                trade_type=trade_type,
                action=TradeAction.BUY,
                strike_price=decision.strike_price,
                expiration_date=decision.expiration_date,
                quantity=decision.quantity,
                confidence=decision.confidence,
                reasoning=f"{decision.reasoning}\n\nRisk: {decision.risk_assessment}\nExpected Move: {decision.expected_move}%\nTime Horizon: {decision.time_horizon}",
                timestamp=datetime.now()
            )
            
            signals.append(signal)
        
        return signals
    
    async def get_trading_signals(self, symbol: str, model: str = "claude-3-sonnet-20240229") -> List[TradeSignal]:
        """Get trading signals for a symbol."""
        decisions = await self.analyze_and_decide(symbol, model)
        return self.convert_to_trade_signals(decisions)



