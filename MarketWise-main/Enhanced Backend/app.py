"""
Enhanced MarketWise Backend API
Complete AI-powered Indian stock market platform
"""
import os
import logging
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity, create_access_token
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key-change-in-production')
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///marketwise.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Payment Gateway Config
app.config['RAZORPAY_KEY_ID'] = os.getenv('RAZORPAY_KEY_ID')
app.config['RAZORPAY_KEY_SECRET'] = os.getenv('RAZORPAY_KEY_SECRET')
app.config['STRIPE_SECRET_KEY'] = os.getenv('STRIPE_SECRET_KEY')

# Zerodha Config
app.config['ZERODHA_API_KEY'] = os.getenv('ZERODHA_API_KEY')
app.config['ZERODHA_API_SECRET'] = os.getenv('ZERODHA_API_SECRET')

# Initialize extensions
CORS(app, resources={r"/*": {"origins": "*"}}, supports_credentials=True)
jwt = JWTManager(app)

# Initialize database
from models.user import db, User, Watchlist, Portfolio, PriceAlert, Trade
db.init_app(app)

# Import services
from auth.auth_service import AuthService, OTPService
from payments.payment_service import PaymentService, DematIntegrationService
from ai_agent.trading_agent import TradingAgent
from ai_agent.sip_recommender import SIPRecommender

# Initialize services
payment_service = None
trading_agent = TradingAgent()
sip_recommender = SIPRecommender()

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ============================================================================
# AUTHENTICATION ENDPOINTS
# ============================================================================

@app.route('/api/auth/register', methods=['POST'])
def register():
    """Register new user"""
    data = request.json
    
    email = data.get('email')
    phone_number = data.get('phone_number')
    password = data.get('password')
    full_name = data.get('full_name')
    
    if not all([email, phone_number, password]):
        return jsonify({'error': 'Missing required fields'}), 400
    
    user, error = AuthService.register_user(email, phone_number, password, full_name)
    
    if error:
        return jsonify({'error': error}), 400
    
    # Generate tokens
    access_token = create_access_token(identity=user.id)
    
    return jsonify({
        'message': 'Registration successful',
        'user': user.to_dict(),
        'access_token': access_token
    }), 201


@app.route('/api/auth/login', methods=['POST'])
def login():
    """Login user"""
    data = request.json
    
    identifier = data.get('identifier')  # Email or phone
    password = data.get('password')
    
    if not identifier or not password:
        return jsonify({'error': 'Missing credentials'}), 400
    
    user, tokens, error = AuthService.login_user(identifier, password)
    
    if error:
        return jsonify({'error': error}), 401
    
    return jsonify({
        'message': 'Login successful',
        'user': user.to_dict(),
        'tokens': tokens
    }), 200


@app.route('/api/auth/send-otp', methods=['POST'])
def send_otp():
    """Send OTP for verification"""
    data = request.json
    identifier = data.get('identifier')  # Phone or email
    otp_type = data.get('type', 'phone')  # 'phone' or 'email'
    
    if not identifier:
        return jsonify({'error': 'Identifier required'}), 400
    
    otp = OTPService.generate_otp(identifier)
    
    if otp_type == 'phone':
        OTPService.send_sms_otp(identifier, otp)
    else:
        OTPService.send_email_otp(identifier, otp)
    
    return jsonify({'message': f'OTP sent to {identifier}'}), 200


@app.route('/api/auth/verify-otp', methods=['POST'])
def verify_otp():
    """Verify OTP"""
    data = request.json
    identifier = data.get('identifier')
    otp = data.get('otp')
    
    if not identifier or not otp:
        return jsonify({'error': 'Missing fields'}), 400
    
    verified, message = OTPService.verify_otp(identifier, otp)
    
    if not verified:
        return jsonify({'error': message}), 400
    
    return jsonify({'message': message}), 200


@app.route('/api/auth/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """Get user profile"""
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    return jsonify(user.to_dict()), 200


# ============================================================================
# SUBSCRIPTION & PAYMENT ENDPOINTS
# ============================================================================

@app.route('/api/plans', methods=['GET'])
def get_plans():
    """Get all subscription plans"""
    return jsonify(PaymentService.get_all_plans()), 200


@app.route('/api/subscription/create-order', methods=['POST'])
@jwt_required()
def create_subscription_order():
    """Create subscription payment order"""
    user_id = get_jwt_identity()
    data = request.json
    plan_name = data.get('plan')
    
    global payment_service
    if not payment_service:
        payment_service = PaymentService()
    
    order, error = payment_service.create_razorpay_order(user_id, plan_name)
    
    if error:
        return jsonify({'error': error}), 400
    
    return jsonify({'order': order}), 200


@app.route('/api/subscription/verify-payment', methods=['POST'])
@jwt_required()
def verify_subscription_payment():
    """Verify and activate subscription"""
    user_id = get_jwt_identity()
    data = request.json
    
    order_id = data.get('order_id')
    payment_id = data.get('payment_id')
    signature = data.get('signature')
    plan_name = data.get('plan')
    
    global payment_service
    if not payment_service:
        payment_service = PaymentService()
    
    verified, error = payment_service.verify_razorpay_payment(order_id, payment_id, signature)
    
    if not verified:
        return jsonify({'error': error}), 400
    
    # Activate subscription
    activated, error = payment_service.activate_subscription(user_id, plan_name, payment_id)
    
    if not activated:
        return jsonify({'error': error}), 400
    
    return jsonify({'message': 'Subscription activated successfully'}), 200


@app.route('/api/subscription/status', methods=['GET'])
@jwt_required()
def subscription_status():
    """Check subscription status"""
    user_id = get_jwt_identity()
    
    global payment_service
    if not payment_service:
        payment_service = PaymentService()
    
    status, info = payment_service.check_subscription_status(user_id)
    
    return jsonify({'status': status, 'info': info}), 200


# ============================================================================
# DEMAT INTEGRATION ENDPOINTS
# ============================================================================

@app.route('/api/demat/connect', methods=['POST'])
@jwt_required()
def connect_demat():
    """Connect demat account"""
    user_id = get_jwt_identity()
    data = request.json
    
    broker = data.get('broker')
    credentials = data.get('credentials')
    
    success, error = DematIntegrationService.connect_demat_account(user_id, broker, credentials)
    
    if not success:
        return jsonify({'error': error}), 400
    
    return jsonify({'message': 'Demat account connected successfully'}), 200


@app.route('/api/demat/disconnect', methods=['POST'])
@jwt_required()
def disconnect_demat():
    """Disconnect demat account"""
    user_id = get_jwt_identity()
    
    success, error = DematIntegrationService.disconnect_demat_account(user_id)
    
    if not success:
        return jsonify({'error': error}), 400
    
    return jsonify({'message': 'Demat account disconnected'}), 200


@app.route('/api/demat/auto-trade', methods=['POST'])
@jwt_required()
def toggle_auto_trade():
    """Enable/disable auto-trading"""
    user_id = get_jwt_identity()
    data = request.json
    enabled = data.get('enabled', True)
    
    success, error = DematIntegrationService.enable_auto_trade(user_id, enabled)
    
    if not success:
        return jsonify({'error': error}), 400
    
    return jsonify({'message': f'Auto-trading {"enabled" if enabled else "disabled"}'}), 200


# ============================================================================
# WATCHLIST & PORTFOLIO ENDPOINTS
# ============================================================================

@app.route('/api/watchlist', methods=['GET', 'POST'])
@jwt_required()
def manage_watchlist():
    """Get or create watchlist"""
    user_id = get_jwt_identity()
    
    if request.method == 'GET':
        watchlists = Watchlist.query.filter_by(user_id=user_id).all()
        return jsonify([{
            'id': w.id,
            'name': w.name,
            'stocks': w.stocks,
            'created_at': w.created_at.isoformat()
        } for w in watchlists]), 200
    
    else:  # POST
        data = request.json
        name = data.get('name', 'My Watchlist')
        stocks = data.get('stocks', [])
        
        watchlist = Watchlist(user_id=user_id, name=name, stocks=stocks)
        db.session.add(watchlist)
        db.session.commit()
        
        return jsonify({'message': 'Watchlist created', 'id': watchlist.id}), 201


@app.route('/api/portfolio', methods=['GET'])
@jwt_required()
def get_portfolio():
    """Get user portfolio"""
    user_id = get_jwt_identity()
    
    portfolio_items = Portfolio.query.filter_by(user_id=user_id).all()
    
    portfolio_data = [{
        'symbol': p.symbol,
        'quantity': p.quantity,
        'average_price': p.average_price,
        'current_price': p.current_price,
        'invested_value': p.invested_value,
        'current_value': p.current_value,
        'profit_loss': p.profit_loss,
        'profit_loss_percent': p.profit_loss_percent
    } for p in portfolio_items]
    
    total_invested = sum(p.invested_value or 0 for p in portfolio_items)
    total_current = sum(p.current_value or 0 for p in portfolio_items)
    total_pl = total_current - total_invested
    total_pl_percent = (total_pl / total_invested * 100) if total_invested > 0 else 0
    
    return jsonify({
        'portfolio': portfolio_data,
        'summary': {
            'total_invested': total_invested,
            'total_current_value': total_current,
            'total_profit_loss': total_pl,
            'total_pl_percent': total_pl_percent
        }
    }), 200


# ============================================================================
# SIP RECOMMENDATION ENDPOINTS
# ============================================================================

@app.route('/api/sip/analyze/<symbol>', methods=['GET'])
@jwt_required()
def analyze_sip(symbol):
    """Analyze stock for SIP suitability"""
    # TODO: Integrate with existing price/data fetching
    # For now, return mock data
    
    analysis = {
        'symbol': symbol,
        'sip_score': 75.5,
        'market_cap_category': 'large_cap',
        'risk_level': 'Medium',
        'expected_annual_return': 15.2,
        'expected_3yr_return': 52.3,
        'expected_5yr_return': 101.4,
        'recommendation': 'Excellent SIP opportunity (Medium risk)',
        'ideal_sip_amount': {'min': 2000, 'recommended': 5000, 'max': 20000},
        'investment_horizon': '3-5 years (minimum)'
    }
    
    return jsonify(analysis), 200


@app.route('/api/sip/portfolio-recommendation', methods=['POST'])
@jwt_required()
def sip_portfolio_recommendation():
    """Get personalized SIP portfolio recommendation"""
    data = request.json
    monthly_budget = data.get('monthly_budget', 10000)
    risk_profile = data.get('risk_profile', 'moderate')
    
    # TODO: Fetch analyzed stocks
    available_stocks = []
    
    recommendation = sip_recommender.create_portfolio_recommendation(
        monthly_budget, risk_profile, available_stocks
    )
    
    return jsonify(recommendation), 200


# ============================================================================
# AI AGENT & TRADING ENDPOINTS
# ============================================================================

@app.route('/api/ai-agent/scan', methods=['POST'])
@jwt_required()
def ai_scan_and_trade():
    """AI agent scans watchlist and executes trades"""
    user_id = get_jwt_identity()
    data = request.json
    watchlist_id = data.get('watchlist_id')
    
    # Get watchlist
    watchlist = Watchlist.query.filter_by(id=watchlist_id, user_id=user_id).first()
    if not watchlist:
        return jsonify({'error': 'Watchlist not found'}), 404
    
    # Scan and trade
    results = trading_agent.scan_and_trade(user_id, watchlist.stocks)
    
    return jsonify({'results': results}), 200


@app.route('/api/trades', methods=['GET'])
@jwt_required()
def get_trades():
    """Get user's trade history"""
    user_id = get_jwt_identity()
    
    trades = Trade.query.filter_by(user_id=user_id).order_by(Trade.created_at.desc()).limit(50).all()
    
    trade_data = [{
        'id': t.id,
        'symbol': t.symbol,
        'trade_type': t.trade_type,
        'quantity': t.quantity,
        'price': t.price,
        'status': t.status,
        'ai_confidence': t.ai_confidence,
        'reason': t.reason,
        'created_at': t.created_at.isoformat()
    } for t in trades]
    
    return jsonify(trade_data), 200


# ============================================================================
# PRICE ALERTS ENDPOINTS
# ============================================================================

@app.route('/api/alerts', methods=['GET', 'POST'])
@jwt_required()
def manage_alerts():
    """Get or create price alerts"""
    user_id = get_jwt_identity()
    
    if request.method == 'GET':
        alerts = PriceAlert.query.filter_by(user_id=user_id, is_active=True).all()
        return jsonify([{
            'id': a.id,
            'symbol': a.symbol,
            'condition': a.condition,
            'target_price': a.target_price,
            'sound_type': a.sound_type,
            'vibration_pattern': a.vibration_pattern
        } for a in alerts]), 200
    
    else:  # POST
        data = request.json
        alert = PriceAlert(
            user_id=user_id,
            symbol=data.get('symbol'),
            condition=data.get('condition'),
            target_price=data.get('target_price'),
            sound_type=data.get('sound_type', 'default'),
            vibration_pattern=data.get('vibration_pattern', 'default')
        )
        db.session.add(alert)
        db.session.commit()
        
        return jsonify({'message': 'Alert created', 'id': alert.id}), 201


# ============================================================================
# LEARNING ASSISTANT ENDPOINTS
# ============================================================================

@app.route('/api/learning/videos', methods=['GET'])
@jwt_required()
def get_learning_videos():
    """Get curated learning videos"""
    category = request.args.get('category', 'basics')
    
    # Curated YouTube video IDs for Indian stock market learning
    videos = {
        'basics': [
            {'id': 'video1', 'title': 'Stock Market Basics for Beginners', 'duration': '15:30'},
            {'id': 'video2', 'title': 'How to Start Investing in Indian Stocks', 'duration': '20:15'},
        ],
        'technical': [
            {'id': 'video3', 'title': 'Technical Analysis Explained', 'duration': '25:00'},
            {'id': 'video4', 'title': 'Reading Candlestick Patterns', 'duration': '18:45'},
        ],
        'fundamental': [
            {'id': 'video5', 'title': 'Fundamental Analysis for Beginners', 'duration': '30:00'},
            {'id': 'video6', 'title': 'How to Read Financial Statements', 'duration': '22:30'},
        ]
    }
    
    return jsonify(videos.get(category, [])), 200


# ============================================================================
# HEALTH & INFO ENDPOINTS
# ============================================================================

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.utcnow().isoformat()}), 200


@app.route('/', methods=['GET'])
def index():
    """API documentation"""
    return jsonify({
        'name': 'MarketWise Enhanced API',
        'version': '2.0',
        'description': 'Complete AI-powered Indian stock market platform',
        'features': [
            'User Authentication (Phone & Email)',
            'Subscription Plans (₹999, ₹1,299, ₹1,999)',
            'Demat Account Integration',
            'AI Trading Agent',
            'SIP Recommendations',
            '24/7 Stock Predictions',
            'Customizable Dashboard',
            'Learning Assistant'
        ]
    }), 200


# ============================================================================
# INITIALIZE DATABASE
# ============================================================================

@app.before_first_request
def create_tables():
    """Create database tables"""
    db.create_all()


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
