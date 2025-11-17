"""
User Model - Enhanced MarketWise Platform
Supports Indian phone numbers and subscription tiers
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt

db = SQLAlchemy()
bcrypt = Bcrypt()

class User(db.Model):
    """User model with subscription and personalization support"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    phone_number = db.Column(db.String(15), unique=True, nullable=False, index=True)  # +91 format
    password_hash = db.Column(db.String(255), nullable=False)
    
    # Profile
    full_name = db.Column(db.String(100))
    is_active = db.Column(db.Boolean, default=True)
    is_verified = db.Column(db.Boolean, default=False)
    email_verified = db.Column(db.Boolean, default=False)
    phone_verified = db.Column(db.Boolean, default=False)
    
    # Subscription
    subscription_tier = db.Column(db.String(20), default='free')  # free, basic, medium, large
    subscription_start = db.Column(db.DateTime, nullable=True)
    subscription_end = db.Column(db.DateTime, nullable=True)
    payment_status = db.Column(db.String(20), default='none')  # none, pending, paid, expired
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Demat Integration
    demat_broker = db.Column(db.String(50))  # zerodha, upstox, angelone, etc.
    demat_user_id = db.Column(db.String(100))
    demat_access_token = db.Column(db.Text)  # encrypted
    demat_connected = db.Column(db.Boolean, default=False)
    demat_auto_trade = db.Column(db.Boolean, default=False)
    
    # Preferences (JSON)
    dashboard_widgets = db.Column(db.JSON, default=dict)  # Customizable dashboard layout
    stock_filters = db.Column(db.JSON, default=dict)  # Preferred filters
    news_categories = db.Column(db.JSON, default=list)  # Selected news categories
    alert_preferences = db.Column(db.JSON, default=dict)  # Sound/vibration settings
    
    # Relationships
    watchlists = db.relationship('Watchlist', backref='user', lazy=True, cascade='all, delete-orphan')
    portfolios = db.relationship('Portfolio', backref='user', lazy=True, cascade='all, delete-orphan')
    alerts = db.relationship('PriceAlert', backref='user', lazy=True, cascade='all, delete-orphan')
    trades = db.relationship('Trade', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
    
    def check_password(self, password):
        """Verify password"""
        return bcrypt.check_password_hash(self.password_hash, password)
    
    def is_premium(self):
        """Check if user has active premium subscription"""
        if not self.subscription_end:
            return False
        return datetime.utcnow() < self.subscription_end and self.payment_status == 'paid'
    
    def get_tier_limits(self):
        """Get limits based on subscription tier"""
        limits = {
            'free': {
                'watchlist_stocks': 5,
                'price_alerts': 3,
                'predictions_per_day': 10,
                'auto_trade': False,
                'ai_agent': False,
                'sip_recommendations': False,
                'advanced_analytics': False,
                'learning_assistant': False
            },
            'basic': {  # ₹999/month
                'watchlist_stocks': 25,
                'price_alerts': 15,
                'predictions_per_day': 50,
                'auto_trade': False,
                'ai_agent': True,
                'sip_recommendations': True,
                'advanced_analytics': True,
                'learning_assistant': True
            },
            'medium': {  # ₹1,299/month
                'watchlist_stocks': 100,
                'price_alerts': 50,
                'predictions_per_day': 200,
                'auto_trade': True,
                'ai_agent': True,
                'sip_recommendations': True,
                'advanced_analytics': True,
                'learning_assistant': True,
                'priority_support': True
            },
            'large': {  # ₹1,999/month
                'watchlist_stocks': -1,  # unlimited
                'price_alerts': -1,
                'predictions_per_day': -1,
                'auto_trade': True,
                'ai_agent': True,
                'sip_recommendations': True,
                'advanced_analytics': True,
                'learning_assistant': True,
                'priority_support': True,
                'dedicated_account_manager': True,
                'api_access': True
            }
        }
        return limits.get(self.subscription_tier, limits['free'])
    
    def to_dict(self):
        """Convert user to dictionary"""
        return {
            'id': self.id,
            'email': self.email,
            'phone_number': self.phone_number,
            'full_name': self.full_name,
            'subscription_tier': self.subscription_tier,
            'is_premium': self.is_premium(),
            'demat_connected': self.demat_connected,
            'demat_broker': self.demat_broker,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'tier_limits': self.get_tier_limits()
        }


class Watchlist(db.Model):
    """User watchlists"""
    __tablename__ = 'watchlists'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    stocks = db.Column(db.JSON, default=list)  # List of ticker symbols
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Portfolio(db.Model):
    """User portfolios"""
    __tablename__ = 'portfolios'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    symbol = db.Column(db.String(20), nullable=False)
    quantity = db.Column(db.Float, nullable=False)
    average_price = db.Column(db.Float, nullable=False)
    current_price = db.Column(db.Float)
    invested_value = db.Column(db.Float)
    current_value = db.Column(db.Float)
    profit_loss = db.Column(db.Float)
    profit_loss_percent = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class PriceAlert(db.Model):
    """Price alerts"""
    __tablename__ = 'price_alerts'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    symbol = db.Column(db.String(20), nullable=False)
    condition = db.Column(db.String(20), nullable=False)  # above, below, change_percent
    target_price = db.Column(db.Float)
    change_percent = db.Column(db.Float)
    is_active = db.Column(db.Boolean, default=True)
    triggered = db.Column(db.Boolean, default=False)
    triggered_at = db.Column(db.DateTime)
    sound_type = db.Column(db.String(50), default='default')
    vibration_pattern = db.Column(db.String(50), default='default')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Trade(db.Model):
    """AI Agent trades"""
    __tablename__ = 'trades'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    symbol = db.Column(db.String(20), nullable=False)
    trade_type = db.Column(db.String(10), nullable=False)  # BUY, SELL
    quantity = db.Column(db.Float, nullable=False)
    price = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, executed, failed, cancelled
    ai_confidence = db.Column(db.Float)
    reason = db.Column(db.Text)
    order_id = db.Column(db.String(100))  # Broker order ID
    executed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
