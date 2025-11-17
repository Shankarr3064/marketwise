"""
AI Trading Agent for MarketWise
Analyzes market conditions and executes trades automatically
Uses advanced ML models and technical indicators
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from kiteconnect import KiteConnect
from models.user import db, User, Trade, Portfolio
import logging

logger = logging.getLogger(__name__)


class TradingAgent:
    """
    Intelligent trading agent that:
    1. Analyzes stocks 24/7
    2. Identifies buy/sell opportunities
    3. Executes trades based on user preferences
    4. Manages risk and position sizing
    """
    
    def __init__(self):
        self.min_confidence = 0.75  # Minimum confidence for trade execution
        self.max_position_size = 0.10  # Max 10% of portfolio per stock
        self.stop_loss_percent = 0.05  # 5% stop loss
        self.take_profit_percent = 0.10  # 10% take profit
    
    def analyze_stock(self, symbol, historical_data, technical_indicators, sentiment_data):
        """
        Comprehensive stock analysis
        Returns: {
            'action': 'BUY'/'SELL'/'HOLD',
            'confidence': 0.0-1.0,
            'reasons': [...],
            'target_price': float,
            'stop_loss': float
        }
        """
        signals = []
        confidence_scores = []
        
        # 1. Technical Analysis
        tech_signal, tech_confidence = self._analyze_technical_indicators(technical_indicators)
        signals.append(tech_signal)
        confidence_scores.append(tech_confidence)
        
        # 2. Sentiment Analysis
        sent_signal, sent_confidence = self._analyze_sentiment(sentiment_data)
        signals.append(sent_signal)
        confidence_scores.append(sent_confidence)
        
        # 3. Trend Analysis
        trend_signal, trend_confidence = self._analyze_trend(historical_data)
        signals.append(trend_signal)
        confidence_scores.append(trend_confidence)
        
        # 4. Volume Analysis
        vol_signal, vol_confidence = self._analyze_volume(historical_data)
        signals.append(vol_signal)
        confidence_scores.append(vol_confidence)
        
        # 5. Support/Resistance Analysis
        sr_signal, sr_confidence = self._analyze_support_resistance(historical_data)
        signals.append(sr_signal)
        confidence_scores.append(sr_confidence)
        
        # Aggregate signals
        buy_votes = sum(1 for s in signals if s == 'BUY')
        sell_votes = sum(1 for s in signals if s == 'SELL')
        
        avg_confidence = np.mean(confidence_scores)
        
        # Decision logic
        if buy_votes >= 3 and avg_confidence >= self.min_confidence:
            action = 'BUY'
        elif sell_votes >= 3 and avg_confidence >= self.min_confidence:
            action = 'SELL'
        else:
            action = 'HOLD'
        
        # Calculate target price and stop loss
        current_price = historical_data['Close'].iloc[-1]
        
        if action == 'BUY':
            target_price = current_price * (1 + self.take_profit_percent)
            stop_loss = current_price * (1 - self.stop_loss_percent)
        elif action == 'SELL':
            target_price = current_price * (1 - self.take_profit_percent)
            stop_loss = current_price * (1 + self.stop_loss_percent)
        else:
            target_price = current_price
            stop_loss = current_price
        
        return {
            'action': action,
            'confidence': avg_confidence,
            'reasons': self._generate_reasons(signals, technical_indicators, sentiment_data),
            'target_price': target_price,
            'stop_loss': stop_loss,
            'current_price': current_price
        }
    
    def _analyze_technical_indicators(self, indicators):
        """Analyze technical indicators"""
        signal_score = 0
        
        # RSI Analysis
        rsi = indicators.get('RSI', 50)
        if rsi < 30:  # Oversold - Buy signal
            signal_score += 2
        elif rsi > 70:  # Overbought - Sell signal
            signal_score -= 2
        
        # MACD Analysis
        macd = indicators.get('MACD', 0)
        macd_signal = indicators.get('MACD_Signal', 0)
        if macd > macd_signal:  # Bullish
            signal_score += 1
        elif macd < macd_signal:  # Bearish
            signal_score -= 1
        
        # Moving Average Crossover
        ema_ratio = indicators.get('EMA_Ratio', 1.0)
        if ema_ratio > 1.02:  # Short MA > Long MA (Bullish)
            signal_score += 1
        elif ema_ratio < 0.98:  # Short MA < Long MA (Bearish)
            signal_score -= 1
        
        # Bollinger Bands
        bb_position = indicators.get('BB_Position', 0.5)
        if bb_position < 0.2:  # Near lower band - Buy
            signal_score += 1
        elif bb_position > 0.8:  # Near upper band - Sell
            signal_score -= 1
        
        # Determine signal and confidence
        if signal_score >= 2:
            return 'BUY', min(abs(signal_score) / 5, 1.0)
        elif signal_score <= -2:
            return 'SELL', min(abs(signal_score) / 5, 1.0)
        else:
            return 'HOLD', 0.5
    
    def _analyze_sentiment(self, sentiment_data):
        """Analyze news sentiment"""
        if not sentiment_data:
            return 'HOLD', 0.5
        
        avg_sentiment = sentiment_data.get('average_sentiment', 0)
        
        if avg_sentiment > 0.3:
            return 'BUY', min((avg_sentiment + 1) / 2, 1.0)
        elif avg_sentiment < -0.3:
            return 'SELL', min((abs(avg_sentiment) + 1) / 2, 1.0)
        else:
            return 'HOLD', 0.5
    
    def _analyze_trend(self, historical_data):
        """Analyze price trend"""
        if len(historical_data) < 20:
            return 'HOLD', 0.5
        
        # Calculate short and long term trends
        short_term = historical_data['Close'].iloc[-5:].mean()
        long_term = historical_data['Close'].iloc[-20:].mean()
        current = historical_data['Close'].iloc[-1]
        
        trend_strength = (short_term - long_term) / long_term
        
        if trend_strength > 0.05:  # Strong uptrend
            return 'BUY', min(abs(trend_strength) * 10, 1.0)
        elif trend_strength < -0.05:  # Strong downtrend
            return 'SELL', min(abs(trend_strength) * 10, 1.0)
        else:
            return 'HOLD', 0.5
    
    def _analyze_volume(self, historical_data):
        """Analyze volume patterns"""
        if len(historical_data) < 20:
            return 'HOLD', 0.5
        
        recent_volume = historical_data['Volume'].iloc[-5:].mean()
        avg_volume = historical_data['Volume'].iloc[-20:].mean()
        
        volume_ratio = recent_volume / avg_volume if avg_volume > 0 else 1.0
        
        price_change = (historical_data['Close'].iloc[-1] - historical_data['Close'].iloc[-5]) / historical_data['Close'].iloc[-5]
        
        # High volume + price increase = Buy
        if volume_ratio > 1.5 and price_change > 0.02:
            return 'BUY', min(volume_ratio / 2, 1.0)
        # High volume + price decrease = Sell
        elif volume_ratio > 1.5 and price_change < -0.02:
            return 'SELL', min(volume_ratio / 2, 1.0)
        else:
            return 'HOLD', 0.5
    
    def _analyze_support_resistance(self, historical_data):
        """Identify support and resistance levels"""
        if len(historical_data) < 50:
            return 'HOLD', 0.5
        
        current_price = historical_data['Close'].iloc[-1]
        high_prices = historical_data['High'].iloc[-50:]
        low_prices = historical_data['Low'].iloc[-50:]
        
        # Find recent resistance (highest high in last 50 days)
        resistance = high_prices.max()
        # Find recent support (lowest low in last 50 days)
        support = low_prices.min()
        
        # Calculate position between support and resistance
        if resistance != support:
            position = (current_price - support) / (resistance - support)
            
            if position < 0.2:  # Near support - potential buy
                return 'BUY', 0.7
            elif position > 0.8:  # Near resistance - potential sell
                return 'SELL', 0.7
        
        return 'HOLD', 0.5
    
    def _generate_reasons(self, signals, indicators, sentiment):
        """Generate human-readable reasons for the decision"""
        reasons = []
        
        # Technical reasons
        rsi = indicators.get('RSI', 50)
        if rsi < 30:
            reasons.append(f"RSI ({rsi:.1f}) indicates oversold condition")
        elif rsi > 70:
            reasons.append(f"RSI ({rsi:.1f}) indicates overbought condition")
        
        # MACD
        macd = indicators.get('MACD', 0)
        macd_signal = indicators.get('MACD_Signal', 0)
        if macd > macd_signal:
            reasons.append("MACD showing bullish crossover")
        elif macd < macd_signal:
            reasons.append("MACD showing bearish crossover")
        
        # Sentiment
        if sentiment:
            avg_sent = sentiment.get('average_sentiment', 0)
            if avg_sent > 0.3:
                reasons.append("Positive news sentiment detected")
            elif avg_sent < -0.3:
                reasons.append("Negative news sentiment detected")
        
        return reasons
    
    def execute_trade(self, user_id, symbol, action, quantity, analysis_result):
        """
        Execute trade through user's connected demat account
        """
        user = User.query.get(user_id)
        if not user or not user.demat_connected or not user.demat_auto_trade:
            logger.warning(f"User {user_id} not authorized for auto-trading")
            return None, "Auto-trading not enabled"
        
        try:
            # Create trade record
            trade = Trade(
                user_id=user_id,
                symbol=symbol,
                trade_type=action,
                quantity=quantity,
                price=analysis_result['current_price'],
                status='pending',
                ai_confidence=analysis_result['confidence'],
                reason='; '.join(analysis_result['reasons'])
            )
            
            db.session.add(trade)
            db.session.flush()  # Get trade ID
            
            # Execute through broker API (Zerodha example)
            if user.demat_broker == 'zerodha':
                order_result = self._execute_zerodha_order(user, symbol, action, quantity, analysis_result['current_price'])
                
                if order_result['success']:
                    trade.status = 'executed'
                    trade.order_id = order_result['order_id']
                    trade.executed_at = datetime.utcnow()
                    
                    # Update portfolio
                    self._update_portfolio(user_id, symbol, action, quantity, analysis_result['current_price'])
                else:
                    trade.status = 'failed'
            
            db.session.commit()
            
            return trade, None
        
        except Exception as e:
            db.session.rollback()
            logger.error(f"Trade execution failed: {str(e)}")
            return None, str(e)
    
    def _execute_zerodha_order(self, user, symbol, action, quantity, price):
        """Execute order through Zerodha API"""
        try:
            # Initialize Kite Connect
            # Note: In production, use stored access token
            kite = KiteConnect(api_key="YOUR_API_KEY")
            kite.set_access_token(user.demat_access_token)
            
            # Place order
            order_id = kite.place_order(
                variety=kite.VARIETY_REGULAR,
                exchange=kite.EXCHANGE_NSE,
                tradingsymbol=symbol.replace('.NS', ''),
                transaction_type=kite.TRANSACTION_TYPE_BUY if action == 'BUY' else kite.TRANSACTION_TYPE_SELL,
                quantity=quantity,
                product=kite.PRODUCT_CNC,
                order_type=kite.ORDER_TYPE_MARKET
            )
            
            return {'success': True, 'order_id': order_id}
        
        except Exception as e:
            logger.error(f"Zerodha order failed: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def _update_portfolio(self, user_id, symbol, action, quantity, price):
        """Update user portfolio after trade execution"""
        portfolio_item = Portfolio.query.filter_by(user_id=user_id, symbol=symbol).first()
        
        if action == 'BUY':
            if portfolio_item:
                # Update existing position
                total_cost = (portfolio_item.average_price * portfolio_item.quantity) + (price * quantity)
                portfolio_item.quantity += quantity
                portfolio_item.average_price = total_cost / portfolio_item.quantity
                portfolio_item.invested_value = portfolio_item.average_price * portfolio_item.quantity
            else:
                # Create new position
                portfolio_item = Portfolio(
                    user_id=user_id,
                    symbol=symbol,
                    quantity=quantity,
                    average_price=price,
                    invested_value=price * quantity
                )
                db.session.add(portfolio_item)
        
        elif action == 'SELL':
            if portfolio_item:
                portfolio_item.quantity -= quantity
                if portfolio_item.quantity <= 0:
                    db.session.delete(portfolio_item)
                else:
                    portfolio_item.invested_value = portfolio_item.average_price * portfolio_item.quantity
        
        db.session.commit()
    
    def scan_and_trade(self, user_id, watchlist_symbols):
        """
        Scan watchlist and execute trades based on signals
        This runs periodically (e.g., every hour during market hours)
        """
        results = []
        
        for symbol in watchlist_symbols:
            try:
                # Get historical data and indicators
                # (integrate with existing prediction system)
                analysis = self.analyze_stock(symbol, None, {}, {})
                
                if analysis['action'] in ['BUY', 'SELL'] and analysis['confidence'] >= self.min_confidence:
                    # Calculate position size
                    quantity = self._calculate_position_size(user_id, symbol, analysis['current_price'])
                    
                    if quantity > 0:
                        trade, error = self.execute_trade(user_id, symbol, analysis['action'], quantity, analysis)
                        results.append({
                            'symbol': symbol,
                            'action': analysis['action'],
                            'confidence': analysis['confidence'],
                            'trade': trade,
                            'error': error
                        })
            
            except Exception as e:
                logger.error(f"Failed to scan {symbol}: {str(e)}")
        
        return results
    
    def _calculate_position_size(self, user_id, symbol, price):
        """Calculate optimal position size based on portfolio and risk management"""
        # Get user's portfolio value
        portfolio = Portfolio.query.filter_by(user_id=user_id).all()
        total_portfolio_value = sum(p.current_value or p.invested_value for p in portfolio)
        
        if total_portfolio_value == 0:
            total_portfolio_value = 100000  # Default starting capital
        
        # Max position size (10% of portfolio)
        max_investment = total_portfolio_value * self.max_position_size
        quantity = int(max_investment / price)
        
        return quantity
