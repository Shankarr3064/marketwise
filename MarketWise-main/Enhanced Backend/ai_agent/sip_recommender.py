"""
SIP (Systematic Investment Plan) Recommendation Engine
Analyzes stocks across all market caps and recommends best SIP opportunities
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
import logging

logger = logging.getLogger(__name__)


class SIPRecommender:
    """
    Intelligent SIP recommendation system that:
    1. Analyzes stocks across large-cap, mid-cap, small-cap
    2. Identifies best SIP opportunities based on fundamentals and technicals
    3. Provides portfolio allocation strategies
    4. Calculates expected returns and risk
    """
    
    # Market cap classifications (in INR Crores)
    LARGE_CAP_MIN = 20000
    MID_CAP_MIN = 5000
    SMALL_CAP_MIN = 0
    
    def __init__(self):
        self.risk_profiles = {
            'conservative': {
                'large_cap': 70,
                'mid_cap': 20,
                'small_cap': 10,
                'min_stability_score': 0.7
            },
            'moderate': {
                'large_cap': 50,
                'mid_cap': 35,
                'small_cap': 15,
                'min_stability_score': 0.6
            },
            'aggressive': {
                'large_cap': 30,
                'mid_cap': 40,
                'small_cap': 30,
                'min_stability_score': 0.5
            }
        }
    
    def analyze_for_sip(self, symbol: str, historical_data: pd.DataFrame, 
                        fundamentals: Dict, market_cap_crores: float) -> Dict:
        """
        Comprehensive SIP analysis for a stock
        Returns suitability score, risk level, and expected returns
        """
        scores = {}
        
        # 1. Historical Performance Analysis
        scores['historical'] = self._analyze_historical_performance(historical_data)
        
        # 2. Volatility Analysis (Lower volatility = Better for SIP)
        scores['volatility'] = self._analyze_volatility(historical_data)
        
        # 3. Consistency Score (Regular growth = Better for SIP)
        scores['consistency'] = self._analyze_consistency(historical_data)
        
        # 4. Fundamental Strength
        scores['fundamentals'] = self._analyze_fundamentals(fundamentals)
        
        # 5. Market Cap Classification
        market_cap_category = self._classify_market_cap(market_cap_crores)
        
        # Calculate overall SIP score (0-100)
        weights = {
            'historical': 0.25,
            'volatility': 0.20,
            'consistency': 0.30,
            'fundamentals': 0.25
        }
        
        overall_score = sum(scores[key] * weights[key] for key in scores)
        
        # Risk assessment
        risk_level = self._calculate_risk_level(scores['volatility'], market_cap_category)
        
        # Expected returns (historical + trend projection)
        expected_returns = self._calculate_expected_returns(historical_data)
        
        return {
            'symbol': symbol,
            'sip_score': overall_score,
            'market_cap_category': market_cap_category,
            'market_cap_crores': market_cap_crores,
            'risk_level': risk_level,
            'expected_annual_return': expected_returns['annual_return'],
            'expected_3yr_return': expected_returns['three_year_return'],
            'expected_5yr_return': expected_returns['five_year_return'],
            'monthly_volatility': scores['volatility'],
            'consistency_score': scores['consistency'],
            'fundamental_score': scores['fundamentals'],
            'recommendation': self._generate_recommendation(overall_score, risk_level),
            'ideal_sip_amount': self._suggest_sip_amount(market_cap_category, risk_level),
            'investment_horizon': self._suggest_investment_horizon(market_cap_category, scores)
        }
    
    def _analyze_historical_performance(self, data: pd.DataFrame) -> float:
        """Analyze historical returns"""
        if len(data) < 252:  # Need at least 1 year of data
            return 50.0
        
        # Calculate CAGR for available period
        start_price = data['Close'].iloc[0]
        end_price = data['Close'].iloc[-1]
        days = len(data)
        years = days / 252
        
        cagr = ((end_price / start_price) ** (1 / years) - 1) * 100
        
        # Normalize to 0-100 score (0% = 0, 20%+ = 100)
        score = min(max(cagr * 5, 0), 100)
        return score
    
    def _analyze_volatility(self, data: pd.DataFrame) -> float:
        """Calculate volatility score (lower volatility = higher score for SIP)"""
        if len(data) < 30:
            return 50.0
        
        # Calculate daily returns
        returns = data['Close'].pct_change().dropna()
        
        # Monthly volatility (annualized)
        monthly_volatility = returns.std() * np.sqrt(252) * 100
        
        # Score: Lower volatility = Higher score
        # 0-10% volatility = 100 score, 50%+ = 0 score
        score = max(100 - (monthly_volatility * 2), 0)
        return score
    
    def _analyze_consistency(self, data: pd.DataFrame) -> float:
        """Measure consistency of growth"""
        if len(data) < 252:
            return 50.0
        
        # Calculate monthly returns
        monthly_data = data.resample('M', on=data.index).last()
        monthly_returns = monthly_data['Close'].pct_change().dropna()
        
        # Percentage of positive months
        positive_months = (monthly_returns > 0).sum()
        total_months = len(monthly_returns)
        consistency_ratio = positive_months / total_months if total_months > 0 else 0.5
        
        # Score based on consistency (60%+ positive months = good)
        score = consistency_ratio * 100
        return score
    
    def _analyze_fundamentals(self, fundamentals: Dict) -> float:
        """Analyze fundamental metrics"""
        if not fundamentals:
            return 50.0
        
        score = 50.0
        
        # P/E Ratio (lower is better, but not too low)
        pe = fundamentals.get('PE', 0)
        if 10 < pe < 25:
            score += 15
        elif 5 < pe < 35:
            score += 10
        
        # Debt to Equity (lower is better)
        debt_equity = fundamentals.get('DebtToEquity', 0)
        if debt_equity < 0.5:
            score += 15
        elif debt_equity < 1.0:
            score += 10
        
        # ROE (higher is better)
        roe = fundamentals.get('ROE', 0)
        if roe > 20:
            score += 20
        elif roe > 15:
            score += 15
        elif roe > 10:
            score += 10
        
        return min(score, 100)
    
    def _classify_market_cap(self, market_cap_crores: float) -> str:
        """Classify stock by market cap"""
        if market_cap_crores >= self.LARGE_CAP_MIN:
            return 'large_cap'
        elif market_cap_crores >= self.MID_CAP_MIN:
            return 'mid_cap'
        else:
            return 'small_cap'
    
    def _calculate_risk_level(self, volatility_score: float, market_cap: str) -> str:
        """Calculate overall risk level"""
        risk_points = 0
        
        # Volatility contribution
        if volatility_score > 70:
            risk_points += 1
        elif volatility_score > 50:
            risk_points += 2
        else:
            risk_points += 3
        
        # Market cap contribution
        if market_cap == 'large_cap':
            risk_points += 1
        elif market_cap == 'mid_cap':
            risk_points += 2
        else:
            risk_points += 3
        
        # Classify risk
        if risk_points <= 2:
            return 'Low'
        elif risk_points <= 4:
            return 'Medium'
        else:
            return 'High'
    
    def _calculate_expected_returns(self, data: pd.DataFrame) -> Dict:
        """Project expected returns based on historical data"""
        if len(data) < 252:
            return {
                'annual_return': 12.0,
                'three_year_return': 40.0,
                'five_year_return': 75.0
            }
        
        # Calculate historical CAGR
        start_price = data['Close'].iloc[0]
        end_price = data['Close'].iloc[-1]
        years = len(data) / 252
        
        historical_cagr = ((end_price / start_price) ** (1 / years) - 1) * 100
        
        # Conservative projection (reduce by 20%)
        projected_annual = historical_cagr * 0.8
        
        # Calculate compound returns
        three_year = ((1 + projected_annual / 100) ** 3 - 1) * 100
        five_year = ((1 + projected_annual / 100) ** 5 - 1) * 100
        
        return {
            'annual_return': round(projected_annual, 2),
            'three_year_return': round(three_year, 2),
            'five_year_return': round(five_year, 2)
        }
    
    def _generate_recommendation(self, score: float, risk: str) -> str:
        """Generate recommendation text"""
        if score >= 75:
            return f"Excellent SIP opportunity ({risk} risk)"
        elif score >= 60:
            return f"Good SIP opportunity ({risk} risk)"
        elif score >= 45:
            return f"Moderate SIP opportunity ({risk} risk)"
        else:
            return f"Not recommended for SIP ({risk} risk)"
    
    def _suggest_sip_amount(self, market_cap: str, risk: str) -> Dict:
        """Suggest SIP amount ranges"""
        base_amounts = {
            'large_cap': {'min': 2000, 'recommended': 5000, 'max': 20000},
            'mid_cap': {'min': 1000, 'recommended': 3000, 'max': 10000},
            'small_cap': {'min': 500, 'recommended': 2000, 'max': 5000}
        }
        
        amounts = base_amounts.get(market_cap, base_amounts['mid_cap'])
        
        # Adjust for risk
        if risk == 'High':
            amounts['recommended'] = int(amounts['recommended'] * 0.7)
        
        return amounts
    
    def _suggest_investment_horizon(self, market_cap: str, scores: Dict) -> str:
        """Suggest ideal investment horizon"""
        if market_cap == 'large_cap':
            return "3-5 years (minimum)"
        elif market_cap == 'mid_cap':
            if scores['consistency'] > 60:
                return "5-7 years (minimum)"
            else:
                return "7-10 years (minimum)"
        else:  # small_cap
            return "7-10 years (minimum)"
    
    def create_portfolio_recommendation(self, user_monthly_budget: float, 
                                       risk_profile: str,
                                       available_stocks: List[Dict]) -> Dict:
        """
        Create diversified SIP portfolio based on user's budget and risk profile
        """
        if risk_profile not in self.risk_profiles:
            risk_profile = 'moderate'
        
        profile = self.risk_profiles[risk_profile]
        
        # Categorize stocks
        large_cap_stocks = [s for s in available_stocks if s['market_cap_category'] == 'large_cap']
        mid_cap_stocks = [s for s in available_stocks if s['market_cap_category'] == 'mid_cap']
        small_cap_stocks = [s for s in available_stocks if s['market_cap_category'] == 'small_cap']
        
        # Sort by SIP score
        large_cap_stocks.sort(key=lambda x: x['sip_score'], reverse=True)
        mid_cap_stocks.sort(key=lambda x: x['sip_score'], reverse=True)
        small_cap_stocks.sort(key=lambda x: x['sip_score'], reverse=True)
        
        # Allocate budget
        allocations = []
        
        # Large cap allocation
        large_cap_budget = user_monthly_budget * (profile['large_cap'] / 100)
        if large_cap_budget >= 1000 and large_cap_stocks:
            num_large_cap = min(3, len(large_cap_stocks))
            per_stock = large_cap_budget / num_large_cap
            for stock in large_cap_stocks[:num_large_cap]:
                allocations.append({
                    'symbol': stock['symbol'],
                    'category': 'large_cap',
                    'monthly_amount': round(per_stock, 0),
                    'sip_score': stock['sip_score'],
                    'expected_annual_return': stock['expected_annual_return']
                })
        
        # Mid cap allocation
        mid_cap_budget = user_monthly_budget * (profile['mid_cap'] / 100)
        if mid_cap_budget >= 500 and mid_cap_stocks:
            num_mid_cap = min(3, len(mid_cap_stocks))
            per_stock = mid_cap_budget / num_mid_cap
            for stock in mid_cap_stocks[:num_mid_cap]:
                allocations.append({
                    'symbol': stock['symbol'],
                    'category': 'mid_cap',
                    'monthly_amount': round(per_stock, 0),
                    'sip_score': stock['sip_score'],
                    'expected_annual_return': stock['expected_annual_return']
                })
        
        # Small cap allocation
        small_cap_budget = user_monthly_budget * (profile['small_cap'] / 100)
        if small_cap_budget >= 500 and small_cap_stocks:
            num_small_cap = min(2, len(small_cap_stocks))
            per_stock = small_cap_budget / num_small_cap
            for stock in small_cap_stocks[:num_small_cap]:
                allocations.append({
                    'symbol': stock['symbol'],
                    'category': 'small_cap',
                    'monthly_amount': round(per_stock, 0),
                    'sip_score': stock['sip_score'],
                    'expected_annual_return': stock['expected_annual_return']
                })
        
        # Calculate portfolio metrics
        total_allocated = sum(a['monthly_amount'] for a in allocations)
        weighted_return = sum(a['monthly_amount'] * a['expected_annual_return'] for a in allocations) / total_allocated if total_allocated > 0 else 0
        
        return {
            'risk_profile': risk_profile,
            'monthly_budget': user_monthly_budget,
            'total_allocated': total_allocated,
            'allocations': allocations,
            'portfolio_expected_return': round(weighted_return, 2),
            'number_of_stocks': len(allocations),
            'diversification_score': self._calculate_diversification_score(allocations)
        }
    
    def _calculate_diversification_score(self, allocations: List[Dict]) -> float:
        """Calculate portfolio diversification score"""
        if not allocations:
            return 0.0
        
        # Check category distribution
        categories = set(a['category'] for a in allocations)
        category_score = len(categories) / 3 * 100  # 3 categories max
        
        # Check number of stocks
        stock_score = min(len(allocations) / 10 * 100, 100)  # 10 stocks = perfect
        
        # Average
        return (category_score + stock_score) / 2
