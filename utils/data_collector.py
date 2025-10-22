"""
Data collection utilities for stock prices, options chains, and earnings data.
"""

import asyncio
import aiohttp
import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import json

from loguru import logger


class DataCollector:
    """Collects market data from various sources."""
    
    def __init__(self):
        self.session = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def get_stock_price(self, symbol: str) -> Dict:
        """Get current stock price and basic info."""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            # Get recent price data
            hist = ticker.history(period="5d")
            current_price = hist['Close'].iloc[-1] if not hist.empty else info.get('currentPrice', 0)
            
            return {
                'symbol': symbol,
                'current_price': current_price,
                'previous_close': info.get('previousClose', 0),
                'market_cap': info.get('marketCap', 0),
                'volume': info.get('volume', 0),
                'avg_volume': info.get('averageVolume', 0),
                'pe_ratio': info.get('trailingPE', 0),
                'beta': info.get('beta', 0),
                'timestamp': datetime.now()
            }
        except Exception as e:
            logger.error(f"Error getting stock price for {symbol}: {e}")
            return {}
    
    async def get_earnings_data(self, symbol: str) -> Dict:
        """Get earnings data and calendar."""
        try:
            ticker = yf.Ticker(symbol)
            calendar = ticker.calendar
            
            if calendar is not None and hasattr(calendar, 'empty') and not calendar.empty:
                next_earnings = calendar.iloc[0] if len(calendar) > 0 else None
                
                return {
                    'symbol': symbol,
                    'next_earnings_date': next_earnings.name if next_earnings is not None else None,
                    'earnings_estimate': next_earnings['Earnings Estimate'] if next_earnings is not None else None,
                    'earnings_actual': next_earnings['Earnings Actual'] if next_earnings is not None else None,
                    'revenue_estimate': next_earnings['Revenue Estimate'] if next_earnings is not None else None,
                    'revenue_actual': next_earnings['Revenue Actual'] if next_earnings is not None else None,
                    'timestamp': datetime.now()
                }
            else:
                # Fallback to info data
                info = ticker.info
                return {
                    'symbol': symbol,
                    'next_earnings_date': info.get('exDividendDate'),
                    'earnings_estimate': None,
                    'earnings_actual': None,
                    'revenue_estimate': None,
                    'revenue_actual': None,
                    'timestamp': datetime.now()
                }
        except Exception as e:
            logger.error(f"Error getting earnings data for {symbol}: {e}")
            return {}
    
    async def get_options_chain(self, symbol: str, expiration_date: Optional[str] = None) -> pd.DataFrame:
        """Get options chain for a symbol."""
        try:
            ticker = yf.Ticker(symbol)
            
            if expiration_date:
                # Get specific expiration
                options = ticker.option_chain(expiration_date)
            else:
                # Get next available expiration
                expirations = ticker.options
                if expirations:
                    expiration_date = expirations[0]
                    options = ticker.option_chain(expiration_date)
                else:
                    return pd.DataFrame()
            
            # Combine calls and puts
            calls = options.calls
            puts = options.puts
            
            # Add option type column
            calls['option_type'] = 'call'
            puts['option_type'] = 'put'
            
            # Combine and clean data
            options_chain = pd.concat([calls, puts], ignore_index=True)
            options_chain['expiration'] = expiration_date
            options_chain['symbol'] = symbol
            
            return options_chain
            
        except Exception as e:
            logger.error(f"Error getting options chain for {symbol}: {e}")
            return pd.DataFrame()
    
    async def get_historical_data(self, symbol: str, period: str = "1y") -> pd.DataFrame:
        """Get historical stock data."""
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period=period)
            return hist
        except Exception as e:
            logger.error(f"Error getting historical data for {symbol}: {e}")
            return pd.DataFrame()
    
    async def get_news_data(self, symbol: str, limit: int = 10) -> List[Dict]:
        """Get recent news for a symbol."""
        try:
            ticker = yf.Ticker(symbol)
            news = ticker.news
            
            return [
                {
                    'title': article.get('title', ''),
                    'summary': article.get('summary', ''),
                    'publisher': article.get('publisher', ''),
                    'link': article.get('link', ''),
                    'published': datetime.fromtimestamp(article.get('providerPublishTime', 0)),
                    'symbol': symbol
                }
                for article in news[:limit]
            ]
        except Exception as e:
            logger.error(f"Error getting news for {symbol}: {e}")
            return []
    
    async def get_analyst_recommendations(self, symbol: str) -> Dict:
        """Get analyst recommendations."""
        try:
            ticker = yf.Ticker(symbol)
            recommendations = ticker.recommendations
            
            if recommendations is not None and hasattr(recommendations, 'empty') and not recommendations.empty:
                latest = recommendations.iloc[-1]
                return {
                    'symbol': symbol,
                    'recommendation': latest.get('Recommendation', ''),
                    'target_price': latest.get('Target', 0),
                    'firm': latest.get('Firm', ''),
                    'date': latest.name,
                    'timestamp': datetime.now()
                }
            else:
                return {}
        except Exception as e:
            logger.error(f"Error getting recommendations for {symbol}: {e}")
            return {}
    
    async def get_market_sentiment(self, symbol: str) -> Dict:
        """Get market sentiment indicators."""
        try:
            ticker = yf.Ticker(symbol)
            
            # Get institutional holders
            institutional_holders = ticker.institutional_holders
            mutual_fund_holders = ticker.mutualfund_holders
            
            # Get insider transactions
            insider_transactions = ticker.insider_transactions
            
            return {
                'symbol': symbol,
                'institutional_holders': institutional_holders.to_dict() if institutional_holders is not None else {},
                'mutual_fund_holders': mutual_fund_holders.to_dict() if mutual_fund_holders is not None else {},
                'insider_transactions': insider_transactions.to_dict() if insider_transactions is not None else {},
                'timestamp': datetime.now()
            }
        except Exception as e:
            logger.error(f"Error getting market sentiment for {symbol}: {e}")
            return {}
    
    async def get_comprehensive_data(self, symbol: str) -> Dict:
        """Get comprehensive data for a symbol."""
        tasks = [
            self.get_stock_price(symbol),
            self.get_earnings_data(symbol),
            self.get_options_chain(symbol),
            self.get_news_data(symbol),
            self.get_analyst_recommendations(symbol),
            self.get_market_sentiment(symbol)
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        return {
            'stock_data': results[0] if not isinstance(results[0], Exception) else {},
            'earnings_data': results[1] if not isinstance(results[1], Exception) else {},
            'options_chain': results[2] if not isinstance(results[2], Exception) else pd.DataFrame(),
            'news': results[3] if not isinstance(results[3], Exception) else [],
            'recommendations': results[4] if not isinstance(results[4], Exception) else {},
            'sentiment': results[5] if not isinstance(results[5], Exception) else {},
            'timestamp': datetime.now()
        }


class EarningsAnalyzer:
    """Analyzes earnings data for trading decisions."""
    
    @staticmethod
    def analyze_earnings_impact(earnings_data: Dict, stock_data: Dict) -> Dict:
        """Analyze potential earnings impact."""
        if not earnings_data or not stock_data:
            return {}
        
        current_price = stock_data.get('current_price', 0)
        previous_close = stock_data.get('previous_close', 0)
        
        # Calculate price movement
        price_change = current_price - previous_close
        price_change_pct = (price_change / previous_close * 100) if previous_close > 0 else 0
        
        # Analyze earnings estimates vs actuals
        earnings_estimate = earnings_data.get('earnings_estimate')
        earnings_actual = earnings_data.get('earnings_actual')
        
        earnings_surprise = None
        if earnings_estimate and earnings_actual:
            earnings_surprise = (earnings_actual - earnings_estimate) / earnings_estimate * 100
        
        return {
            'current_price': current_price,
            'price_change': price_change,
            'price_change_pct': price_change_pct,
            'earnings_surprise': earnings_surprise,
            'volatility_expected': abs(price_change_pct) > 2,  # High volatility if >2% move
            'analysis_timestamp': datetime.now()
        }
    
    @staticmethod
    def get_earnings_play_options(options_chain: pd.DataFrame, stock_price: float, 
                                earnings_date: str) -> Dict:
        """Get recommended options plays for earnings."""
        if options_chain.empty:
            return {}
        
        # Filter options near current price
        atm_options = options_chain[
            (options_chain['strike'] >= stock_price * 0.95) & 
            (options_chain['strike'] <= stock_price * 1.05)
        ]
        
        # Find liquid options (high volume/open interest)
        liquid_options = atm_options[
            (atm_options['volume'] > 100) | (atm_options['openInterest'] > 1000)
        ]
        
        # Calculate time to expiration
        if earnings_date:
            if isinstance(earnings_date, str):
                exp_date = datetime.strptime(earnings_date, '%Y-%m-%d')
            elif isinstance(earnings_date, (int, float)):
                exp_date = datetime.fromtimestamp(earnings_date)
            else:
                exp_date = datetime.now()
        else:
            exp_date = datetime.now()
        
        days_to_exp = (exp_date - datetime.now()).days
        
        return {
            'at_the_money_options': atm_options.to_dict('records'),
            'liquid_options': liquid_options.to_dict('records'),
            'days_to_expiration': days_to_exp,
            'recommended_strikes': liquid_options['strike'].tolist() if not liquid_options.empty else [],
            'analysis_timestamp': datetime.now()
        }
