#!/usr/bin/env python3
"""
Fetch and analyze options chain data using Alpaca's Options Chain API
"""

import asyncio
import json
import httpx
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from loguru import logger

# Initialize logger
logger.add("logs/options_chain_analysis.log", rotation="1 day")

class OptionsChainAnalyzer:
    """Analyzes options chain data from Alpaca API."""
    
    def __init__(self):
        """Initialize the options chain analyzer."""
        from config.settings import TradingConfig
        self.config = TradingConfig.from_env()
        
        # Alpaca options data API endpoint
        self.base_url = "https://data.alpaca.markets/v1beta1/options"
        self.headers = {
            "APCA-API-KEY-ID": self.config.alpaca_api_key,
            "APCA-API-SECRET-KEY": self.config.alpaca_secret_key
        }
        
        logger.info("Options chain analyzer initialized")
    
    async def get_options_chain(self, underlying_symbol: str, **filters) -> Dict:
        """Fetch options chain for a given underlying symbol."""
        try:
            url = f"{self.base_url}/snapshots/{underlying_symbol}"
            
            # Build query parameters
            params = {}
            if 'feed' in filters:
                params['feed'] = filters['feed']
            if 'limit' in filters:
                params['limit'] = filters['limit']
            if 'type' in filters:
                params['type'] = filters['type']
            if 'strike_price_gte' in filters:
                params['strike_price_gte'] = filters['strike_price_gte']
            if 'strike_price_lte' in filters:
                params['strike_price_lte'] = filters['strike_price_lte']
            if 'expiration_date' in filters:
                params['expiration_date'] = filters['expiration_date']
            if 'expiration_date_gte' in filters:
                params['expiration_date_gte'] = filters['expiration_date_gte']
            if 'expiration_date_lte' in filters:
                params['expiration_date_lte'] = filters['expiration_date_lte']
            
            logger.info(f"📊 Fetching options chain for {underlying_symbol}")
            logger.info(f"🔗 URL: {url}")
            logger.info(f"📋 Params: {params}")
            
            async with httpx.AsyncClient() as client:
                response = await client.get(url, headers=self.headers, params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    logger.info(f"✅ Successfully fetched options chain for {underlying_symbol}")
                    return data
                else:
                    logger.error(f"❌ Error fetching options chain: {response.status_code} - {response.text}")
                    return {}
                    
        except Exception as e:
            logger.error(f"❌ Exception fetching options chain for {underlying_symbol}: {e}")
            return {}
    
    def analyze_options_chain(self, chain_data: Dict, underlying_symbol: str) -> Dict:
        """Analyze the options chain data and extract key insights."""
        try:
            if not chain_data or 'snapshots' not in chain_data:
                logger.warning(f"No snapshots data for {underlying_symbol}")
                return {}
            
            snapshots = chain_data['snapshots']
            logger.info(f"📊 Analyzing {len(snapshots)} options contracts for {underlying_symbol}")
            
            analysis = {
                'underlying_symbol': underlying_symbol,
                'total_contracts': len(snapshots),
                'calls': [],
                'puts': [],
                'expiration_dates': set(),
                'strike_prices': set(),
                'volume_analysis': {},
                'greeks_analysis': {},
                'recommendations': []
            }
            
            # Process each option contract
            for symbol, snapshot in snapshots.items():
                try:
                    # Extract contract details from symbol
                    contract_info = self._parse_options_symbol(symbol)
                    if not contract_info:
                        continue
                    
                    # Add to analysis
                    analysis['expiration_dates'].add(contract_info['expiration_date'])
                    analysis['strike_prices'].add(contract_info['strike_price'])
                    
                    # Separate calls and puts
                    if contract_info['type'] == 'call':
                        analysis['calls'].append({
                            'symbol': symbol,
                            'strike': contract_info['strike_price'],
                            'expiration': contract_info['expiration_date'],
                            'snapshot': snapshot
                        })
                    else:
                        analysis['puts'].append({
                            'symbol': symbol,
                            'strike': contract_info['strike_price'],
                            'expiration': contract_info['expiration_date'],
                            'snapshot': snapshot
                        })
                    
                    # Volume analysis
                    if 'latest_trade' in snapshot and snapshot['latest_trade']:
                        trade = snapshot['latest_trade']
                        volume = trade.get('size', 0)
                        if volume > 0:
                            analysis['volume_analysis'][symbol] = volume
                    
                    # Greeks analysis
                    if 'latest_quote' in snapshot and snapshot['latest_quote']:
                        quote = snapshot['latest_quote']
                        if 'greeks' in quote:
                            greeks = quote['greeks']
                            analysis['greeks_analysis'][symbol] = greeks
                            
                except Exception as e:
                    logger.error(f"Error processing contract {symbol}: {e}")
                    continue
            
            # Generate recommendations
            analysis['recommendations'] = self._generate_recommendations(analysis)
            
            # Convert sets to lists for JSON serialization
            analysis['expiration_dates'] = list(analysis['expiration_dates'])
            analysis['strike_prices'] = list(analysis['strike_prices'])
            
            logger.info(f"✅ Analysis complete for {underlying_symbol}")
            return analysis
            
        except Exception as e:
            logger.error(f"❌ Error analyzing options chain: {e}")
            return {}
    
    def _parse_options_symbol(self, symbol: str) -> Optional[Dict]:
        """Parse Alpaca options symbol format."""
        try:
            # Format: SYMBOL + YYMMDD + C/P + StrikePrice
            # Example: AAPL251024C00225000
            # Pattern: AAPL(4) + 251024(6) + C(1) + 00225000(8) = 19 chars total
            
            if len(symbol) < 15:  # Minimum length for valid options symbol
                return None
            
            # Find the call/put indicator (C or P) - should be at position 10 for 4-char symbols
            # Look for C or P in the expected positions
            for i in range(8, min(12, len(symbol) - 8)):  # Check positions 8-11
                if symbol[i] in ['C', 'P']:
                    underlying = symbol[:i-6]  # Everything before YYMMDD
                    date_str = symbol[i-6:i]    # YYMMDD
                    option_type = symbol[i]     # C or P
                    strike_str = symbol[i+1:]   # Strike price (8 digits)
                    
                    # Validate the structure
                    if len(date_str) != 6 or len(strike_str) != 8:
                        continue
                    
                    # Parse date (YYMMDD format)
                    year = 2000 + int(date_str[:2])
                    month = int(date_str[2:4])
                    day = int(date_str[4:6])
                    expiration_date = f"{year}-{month:02d}-{day:02d}"
                    
                    # Parse strike price (8 digits, divide by 1000)
                    strike_price = float(strike_str) / 1000
                    
                    return {
                        'underlying': underlying,
                        'expiration_date': expiration_date,
                        'type': 'call' if option_type == 'C' else 'put',
                        'strike_price': strike_price,
                        'raw_symbol': symbol
                    }
            
            logger.warning(f"Could not parse options symbol: {symbol}")
            return None
            
        except Exception as e:
            logger.error(f"Error parsing options symbol {symbol}: {e}")
            return None
    
    def _generate_recommendations(self, analysis: Dict) -> List[str]:
        """Generate trading recommendations based on options chain analysis."""
        recommendations = []
        
        try:
            # High volume recommendations
            if analysis['volume_analysis']:
                high_volume = max(analysis['volume_analysis'].items(), key=lambda x: x[1])
                recommendations.append(f"High volume contract: {high_volume[0]} (volume: {high_volume[1]})")
            
            # Strike price analysis
            if analysis['strike_prices']:
                strikes = sorted(analysis['strike_prices'])
                atm_strikes = strikes[len(strikes)//2-1:len(strikes)//2+2]  # Around the money
                recommendations.append(f"ATM strikes: {atm_strikes}")
            
            # Expiration analysis
            if analysis['expiration_dates']:
                exp_dates = sorted(analysis['expiration_dates'])
                recommendations.append(f"Available expirations: {exp_dates[:3]}...")  # Show first 3
            
            # Greeks analysis
            if analysis['greeks_analysis']:
                recommendations.append(f"Greeks available for {len(analysis['greeks_analysis'])} contracts")
            
        except Exception as e:
            logger.error(f"Error generating recommendations: {e}")
        
        return recommendations
    
    async def analyze_multiple_symbols(self, symbols: List[str]) -> Dict:
        """Analyze options chains for multiple underlying symbols."""
        results = {}
        
        logger.info(f"🚀 Analyzing options chains for {len(symbols)} symbols: {symbols}")
        
        for symbol in symbols:
            try:
                # Fetch options chain
                chain_data = await self.get_options_chain(symbol, limit=100)
                
                # Analyze the chain
                analysis = self.analyze_options_chain(chain_data, symbol)
                
                if analysis:
                    results[symbol] = analysis
                    logger.info(f"✅ Completed analysis for {symbol}")
                else:
                    logger.warning(f"⚠️ No analysis data for {symbol}")
                
                # Small delay to avoid rate limiting
                await asyncio.sleep(0.5)
                
            except Exception as e:
                logger.error(f"❌ Error analyzing {symbol}: {e}")
                continue
        
        logger.info(f"🎉 Completed analysis for {len(results)} symbols")
        return results

async def main():
    """Main execution function."""
    print("🚀 AI Trading Bot - Options Chain Analysis")
    print("=" * 50)
    
    analyzer = OptionsChainAnalyzer()
    
    # Symbols we're currently trading
    symbols = ["AAPL", "TSLA", "NVDA", "SPY"]
    
    print(f"📊 Analyzing options chains for: {', '.join(symbols)}")
    print("🔗 Using Alpaca Options Chain API")
    print()
    
    # Analyze all symbols
    results = await analyzer.analyze_multiple_symbols(symbols)
    
    # Display results
    print("\n📈 OPTIONS CHAIN ANALYSIS RESULTS")
    print("=" * 50)
    
    for symbol, analysis in results.items():
        print(f"\n🎯 {symbol} Options Chain:")
        print(f"  📊 Total Contracts: {analysis.get('total_contracts', 0)}")
        print(f"  📞 Calls: {len(analysis.get('calls', []))}")
        print(f"  📉 Puts: {len(analysis.get('puts', []))}")
        print(f"  📅 Expiration Dates: {len(analysis.get('expiration_dates', []))}")
        print(f"  💰 Strike Prices: {len(analysis.get('strike_prices', []))}")
        
        # Show recommendations
        recommendations = analysis.get('recommendations', [])
        if recommendations:
            print(f"  💡 Recommendations:")
            for rec in recommendations[:3]:  # Show first 3
                print(f"    • {rec}")
    
    # Save detailed results
    output_file = f"data/options_chain_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=4, default=str)
    
    print(f"\n💾 Detailed analysis saved to: {output_file}")
    print("📋 Check logs/options_chain_analysis.log for detailed logs")

if __name__ == "__main__":
    asyncio.run(main())
