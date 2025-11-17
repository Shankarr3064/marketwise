"""
Payment Gateway Integration for MarketWise
Supports Razorpay (Primary for India) and Stripe (Backup)
"""
import razorpay
import stripe
from datetime import datetime, timedelta
from flask import current_app
from models.user import db, User


class PaymentService:
    """Handle subscription payments"""
    
    # Subscription plans (in INR)
    PLANS = {
        'basic': {
            'name': 'Basic Plan',
            'price': 999,
            'duration_days': 30,
            'features': [
                '25 watchlist stocks',
                '15 price alerts',
                '50 predictions per day',
                'AI-powered insights',
                'SIP recommendations',
                'Advanced analytics',
                'Learning assistant'
            ]
        },
        'medium': {
            'name': 'Medium Plan',
            'price': 1299,
            'duration_days': 30,
            'features': [
                '100 watchlist stocks',
                '50 price alerts',
                '200 predictions per day',
                'Auto-trading (AI Agent)',
                'AI-powered insights',
                'SIP recommendations',
                'Advanced analytics',
                'Learning assistant',
                'Priority support'
            ]
        },
        'large': {
            'name': 'Large Plan',
            'price': 1999,
            'duration_days': 30,
            'features': [
                'Unlimited watchlist stocks',
                'Unlimited price alerts',
                'Unlimited predictions',
                'Auto-trading (AI Agent)',
                'AI-powered insights',
                'SIP recommendations',
                'Advanced analytics',
                'Learning assistant',
                'Priority support',
                'Dedicated account manager',
                'API access'
            ]
        }
    }
    
    def __init__(self):
        """Initialize payment gateways"""
        # Razorpay (Primary - Best for India)
        self.razorpay_client = razorpay.Client(
            auth=(
                current_app.config.get('RAZORPAY_KEY_ID'),
                current_app.config.get('RAZORPAY_KEY_SECRET')
            )
        )
        
        # Stripe (Backup)
        stripe.api_key = current_app.config.get('STRIPE_SECRET_KEY')
    
    def create_razorpay_order(self, user_id, plan_name):
        """Create Razorpay order for subscription"""
        if plan_name not in self.PLANS:
            return None, "Invalid plan"
        
        plan = self.PLANS[plan_name]
        amount = plan['price'] * 100  # Convert to paise
        
        try:
            order = self.razorpay_client.order.create({
                'amount': amount,
                'currency': 'INR',
                'receipt': f'SUB_{user_id}_{datetime.utcnow().timestamp()}',
                'payment_capture': 1,
                'notes': {
                    'user_id': user_id,
                    'plan': plan_name,
                    'plan_name': plan['name']
                }
            })
            
            return order, None
        
        except Exception as e:
            return None, f"Order creation failed: {str(e)}"
    
    def verify_razorpay_payment(self, order_id, payment_id, signature):
        """Verify Razorpay payment signature"""
        try:
            params = {
                'razorpay_order_id': order_id,
                'razorpay_payment_id': payment_id,
                'razorpay_signature': signature
            }
            
            self.razorpay_client.utility.verify_payment_signature(params)
            return True, None
        
        except Exception as e:
            return False, f"Payment verification failed: {str(e)}"
    
    def activate_subscription(self, user_id, plan_name, payment_id=None):
        """Activate user subscription after successful payment"""
        user = User.query.get(user_id)
        if not user:
            return False, "User not found"
        
        if plan_name not in self.PLANS:
            return False, "Invalid plan"
        
        plan = self.PLANS[plan_name]
        
        try:
            user.subscription_tier = plan_name
            user.payment_status = 'paid'
            user.subscription_start = datetime.utcnow()
            user.subscription_end = datetime.utcnow() + timedelta(days=plan['duration_days'])
            
            db.session.commit()
            
            return True, None
        
        except Exception as e:
            db.session.rollback()
            return False, f"Subscription activation failed: {str(e)}"
    
    def cancel_subscription(self, user_id):
        """Cancel user subscription"""
        user = User.query.get(user_id)
        if not user:
            return False, "User not found"
        
        try:
            user.subscription_tier = 'free'
            user.payment_status = 'cancelled'
            # Don't immediately expire - let them use until end date
            
            db.session.commit()
            return True, None
        
        except Exception as e:
            db.session.rollback()
            return False, f"Cancellation failed: {str(e)}"
    
    def check_subscription_status(self, user_id):
        """Check if subscription needs renewal"""
        user = User.query.get(user_id)
        if not user:
            return None, "User not found"
        
        if not user.subscription_end:
            return 'no_subscription', None
        
        if datetime.utcnow() > user.subscription_end:
            # Subscription expired, downgrade to free
            if user.subscription_tier != 'free':
                user.subscription_tier = 'free'
                user.payment_status = 'expired'
                db.session.commit()
            return 'expired', None
        
        # Check if expiring soon (within 7 days)
        days_left = (user.subscription_end - datetime.utcnow()).days
        if days_left <= 7:
            return 'expiring_soon', days_left
        
        return 'active', days_left
    
    def get_payment_history(self, user_id):
        """Get user's payment history from Razorpay"""
        try:
            # Fetch payments from Razorpay
            payments = self.razorpay_client.payment.all({
                'count': 50
            })
            
            # Filter by user
            user_payments = [
                p for p in payments['items']
                if p.get('notes', {}).get('user_id') == str(user_id)
            ]
            
            return user_payments, None
        
        except Exception as e:
            return None, f"Failed to fetch payment history: {str(e)}"
    
    @staticmethod
    def get_plan_details(plan_name):
        """Get plan details"""
        return PaymentService.PLANS.get(plan_name)
    
    @staticmethod
    def get_all_plans():
        """Get all available plans"""
        return PaymentService.PLANS


class DematIntegrationService:
    """Handle Demat account integration for auto-trading"""
    
    SUPPORTED_BROKERS = {
        'zerodha': {
            'name': 'Zerodha Kite',
            'api_type': 'kiteconnect',
            'requires_api_key': True
        },
        'upstox': {
            'name': 'Upstox',
            'api_type': 'upstox',
            'requires_api_key': True
        },
        'angelone': {
            'name': 'Angel One',
            'api_type': 'smartapi',
            'requires_api_key': True
        },
        'fyers': {
            'name': 'Fyers',
            'api_type': 'fyers',
            'requires_api_key': True
        }
    }
    
    @staticmethod
    def connect_demat_account(user_id, broker, credentials):
        """
        Connect user's demat account
        credentials: {'api_key': '...', 'api_secret': '...', 'user_id': '...'}
        """
        user = User.query.get(user_id)
        if not user:
            return False, "User not found"
        
        if broker not in DematIntegrationService.SUPPORTED_BROKERS:
            return False, "Unsupported broker"
        
        # Check if user has permission (Medium or Large plan)
        tier_limits = user.get_tier_limits()
        if not tier_limits.get('auto_trade'):
            return False, "Upgrade to Medium or Large plan to enable auto-trading"
        
        try:
            # Validate credentials (implement broker-specific validation)
            if broker == 'zerodha':
                # Validate Zerodha credentials
                pass
            
            # Store encrypted credentials
            user.demat_broker = broker
            user.demat_user_id = credentials.get('user_id')
            # TODO: Encrypt access token before storing
            user.demat_access_token = credentials.get('access_token')
            user.demat_connected = True
            
            db.session.commit()
            return True, None
        
        except Exception as e:
            db.session.rollback()
            return False, f"Demat connection failed: {str(e)}"
    
    @staticmethod
    def disconnect_demat_account(user_id):
        """Disconnect demat account"""
        user = User.query.get(user_id)
        if not user:
            return False, "User not found"
        
        try:
            user.demat_connected = False
            user.demat_auto_trade = False
            user.demat_access_token = None
            
            db.session.commit()
            return True, None
        
        except Exception as e:
            db.session.rollback()
            return False, f"Disconnection failed: {str(e)}"
    
    @staticmethod
    def enable_auto_trade(user_id, enabled=True):
        """Enable/disable auto-trading"""
        user = User.query.get(user_id)
        if not user:
            return False, "User not found"
        
        if not user.demat_connected:
            return False, "Demat account not connected"
        
        tier_limits = user.get_tier_limits()
        if not tier_limits.get('auto_trade'):
            return False, "Upgrade to Medium or Large plan to enable auto-trading"
        
        try:
            user.demat_auto_trade = enabled
            db.session.commit()
            return True, None
        
        except Exception as e:
            db.session.rollback()
            return False, f"Failed to update auto-trade status: {str(e)}"
