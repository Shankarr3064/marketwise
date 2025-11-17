# 🚀 MarketWise Enhanced - Complete AI-Powered Indian Stock Market Platform

**MarketWise Enhanced** is a revolutionary full-stack platform that combines **AI-driven predictions**, **automated trading**, **SIP recommendations**, and **personalized insights** for the Indian stock market. Built with cutting-edge technology to help investors make smarter decisions 24/7.

---

## ✨ Game-Changing Features

### 🔐 **Secure Authentication System**
- **Indian Mobile Number Login** (+91 format with validation)
- **Email Authentication** with OTP verification
- **Secure Password** with bcrypt hashing
- **JWT Token** based session management
- **Phone & Email Verification** via OTP

### 💳 **Flexible Subscription Plans** (Targeting Indian Market)
- **Free Plan** - Basic features for beginners
- **Basic Plan - ₹999/month** 
  - 25 watchlist stocks
  - 15 price alerts
  - 50 predictions/day
  - AI insights & SIP recommendations
  - Learning assistant access
  
- **Medium Plan - ₹1,299/month** 
  - 100 watchlist stocks
  - 50 price alerts
  - 200 predictions/day
  - **AI Auto-Trading** (Demat integration)
  - Advanced analytics
  - Priority support
  
- **Large Plan - ₹1,999/month** 
  - **Unlimited** watchlist & alerts
  - **Unlimited** predictions
  - **Full AI Auto-Trading**
  - Dedicated account manager
  - API access for algorithmic trading

### 🤖 **AI Trading Agent** (USP - First in India!)
- **24/7 Market Monitoring** - Never miss an opportunity
- **Automatic Buy/Sell Execution** via Demat account integration
- **Multi-Factor Analysis**:
  - Technical indicators (RSI, MACD, Moving Averages)
  - Sentiment analysis from news
  - Volume patterns
  - Support/Resistance levels
  - Trend analysis
- **Smart Risk Management** (5% stop-loss, 10% take-profit)
- **Confidence-Based Trading** (minimum 75% confidence)
- **Supports Multiple Brokers**: Zerodha, Upstox, Angel One, Fyers

### 📊 **SIP Recommendation Engine** (Revolutionary for India!)
- **Analyzes ALL Market Caps**: Large-cap, Mid-cap, Small-cap
- **Personalized Portfolio Creation** based on:
  - Monthly budget
  - Risk profile (Conservative, Moderate, Aggressive)
  - Investment goals
- **Scientific Scoring System** (0-100):
  - Historical performance analysis
  - Volatility assessment
  - Consistency scoring
  - Fundamental strength
- **Expected Returns Calculator** (1-year, 3-year, 5-year projections)
- **Optimal Allocation Strategy** across market caps
- **Diversification Score** for portfolio health

### 🎨 **Customizable Dashboard** (Drag-and-Drop)
Users can personalize their dashboard with:
- **Watchlist Widgets** - Track favorite stocks
- **Portfolio Summary** - Real-time P&L in INR
- **Top Gainers/Losers** - NSE/BSE movers
- **News Feed** - Curated Indian market news
- **Price Alerts** - Visual indicators
- **AI Predictions** - Latest recommendations
- **SIP Progress** - Track SIP investments

### 📈 **Advanced Stock Filters**
- **Market Cap Filter**: Large-cap, Mid-cap, Small-cap
- **Sector Filter**: IT, Banking, Pharma, Auto, Energy, etc.
- **Exchange Filter**: NSE, BSE, or both
- **Price Range**: Custom min-max filters
- **Performance Filters**: 1D, 1W, 1M, 3M, 1Y returns
- **Volume Filters**: High volume stocks
- **Save Filters**: Store favorite filter combinations

### 📰 **Personalized News Feed**
Category-based filtering for Indian market:
- Market Updates
- Company News
- Sector Analysis
- Economic Policy
- IPO News
- Regulatory Updates
- Global Market Impact

### 🔔 **Smart Alert System**
- **Price Alerts**: Above/Below target price
- **Percentage Change Alerts**: ±X% moves
- **Volume Spike Alerts**
- **Customizable Sounds**: Choose from multiple alert tones
- **Vibration Patterns**: Different patterns for different alerts
- **Multi-channel Delivery**: Email, SMS, Push notifications

### 📚 **AI Learning Assistant** (Free Educational Content)
Curated content for beginners and advanced traders:
- **Beginner Course**:
  - Stock market basics
  - How to start investing
  - Understanding Demat accounts
  - Reading stock charts
  
- **Technical Analysis**:
  - Candlestick patterns
  - Indicators (RSI, MACD, Bollinger Bands)
  - Chart patterns
  - Volume analysis
  
- **Fundamental Analysis**:
  - Reading financial statements
  - PE ratio, EPS, ROE analysis
  - Sector-specific metrics
  - Annual report analysis
  
- **SIP & Long-term Investing**:
  - Power of compounding
  - SIP strategies
  - Rebalancing portfolio
  - Tax-efficient investing

### 💼 **Portfolio Management**
- **Real-time Tracking** in INR
- **Profit/Loss Analysis** (absolute & percentage)
- **Average Buy Price** calculation
- **Current Value** updates
- **Performance Charts**
- **Tax Implications** calculator
- **Export Reports** (PDF/Excel)

### 🔮 **Enhanced "What If" Scenarios**
Advanced quantitative analysis:
- Merger & Acquisition impact
- Regulatory changes
- Natural disasters
- Strike/Labor issues
- Currency fluctuations
- Interest rate changes
- **Historical Event Studies** with CAR (Cumulative Abnormal Returns)
- **Probability Distribution** of outcomes
- **Monte Carlo Simulations**

### 🔗 **Demat Account Integration**
Supported brokers for auto-trading:
- ✅ **Zerodha** (Kite Connect API)
- ✅ **Upstox**
- ✅ **Angel One**
- ✅ **Fyers**

Secure OAuth-based connection with encrypted credentials.

---

## 🏗️ Technical Architecture

### **Backend** (Python Flask)
```
Enhanced Backend/
├── app.py                      # Main Flask application
├── requirements.txt            # Dependencies
├── models/
│   └── user.py                # User, Portfolio, Trade models
├── auth/
│   └── auth_service.py        # Authentication & OTP
├── payments/
│   └── payment_service.py     # Razorpay/Stripe integration
├── ai_agent/
│   ├── trading_agent.py       # AI trading logic
│   └── sip_recommender.py     # SIP analysis engine
├── services/
│   └── (prediction services from original)
└── utils/
```

**Key Technologies**:
- Flask + Flask-JWT-Extended
- SQLAlchemy (PostgreSQL/SQLite)
- Razorpay & Stripe for payments
- KiteConnect for Zerodha API
- Scikit-learn for ML models
- Transformers for sentiment analysis
- APScheduler for 24/7 monitoring

### **Frontend** (Modern HTML/CSS/JS)
```
Enhanced Frontend/
├── login.html                 # Secure login page
├── register.html              # Registration with validation
├── dashboard.html             # Customizable dashboard
├── subscription.html          # Pricing & payment
├── portfolio.html             # Portfolio tracking
├── sip-recommendations.html   # SIP analysis
├── ai-trading.html           # AI agent control panel
├── learning.html             # Educational content
├── alerts.html               # Price alert management
└── (original pages - home, predict, whatif, aboutus)
```

**Key Technologies**:
- Tailwind CSS for styling
- Vanilla JavaScript for interactivity
- Chart.js for visualizations
- GridStack.js for drag-and-drop widgets
- SortableJS for reordering

---

## 🚀 Quick Start Guide

### Prerequisites
- Python 3.9+
- Node.js 16+ (optional, for frontend tooling)
- PostgreSQL (or SQLite for development)
- Razorpay account for payments
- Zerodha Kite API credentials (for trading)

### Backend Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd MarketWise-main
```

2. **Create virtual environment**
```bash
cd "Enhanced Backend"
python -m venv venv

# On Windows
venv\Scripts\activate

# On Mac/Linux
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**

Create `.env` file:
```env
# Flask Configuration
SECRET_KEY=your-super-secret-key-change-this
JWT_SECRET_KEY=your-jwt-secret-key

# Database
DATABASE_URL=postgresql://user:password@localhost/marketwise
# OR for SQLite (development)
# DATABASE_URL=sqlite:///marketwise.db

# Razorpay (Indian Payment Gateway)
RAZORPAY_KEY_ID=your_razorpay_key_id
RAZORPAY_KEY_SECRET=your_razorpay_secret

# Stripe (Backup Payment Gateway)
STRIPE_SECRET_KEY=your_stripe_secret

# Zerodha Kite API
ZERODHA_API_KEY=your_zerodha_api_key
ZERODHA_API_SECRET=your_zerodha_secret

# Google Gemini (for AI insights)
GOOGLE_API_KEY=your_google_api_key

# SMS Gateway (for OTP)
SMS_API_KEY=your_sms_gateway_key
SMS_API_SECRET=your_sms_secret

# Email Configuration
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password
```

5. **Initialize database**
```bash
python
>>> from app import app, db
>>> with app.app_context():
>>>     db.create_all()
>>> exit()
```

6. **Run the backend**
```bash
python app.py
```

Backend will start on `http://localhost:5000`

### Frontend Setup

1. **Navigate to frontend**
```bash
cd "../Enhanced Frontend"
```

2. **Update API endpoint**

In each HTML file, update the `API_URL` constant:
```javascript
const API_URL = 'http://localhost:5000/api';
// OR for production
const API_URL = 'https://your-domain.com/api';
```

3. **Serve frontend**

Option 1: Simple HTTP server
```bash
python -m http.server 8080
```

Option 2: Using Node.js
```bash
npx http-server -p 8080
```

Access frontend at `http://localhost:8080`

---

## 🔄 Deployment Guide

### Backend Deployment (Heroku/Railway/DigitalOcean)

1. **Heroku Example**
```bash
# Login to Heroku
heroku login

# Create app
heroku create marketwise-api

# Add PostgreSQL
heroku addons:create heroku-postgresql:hobby-dev

# Set environment variables
heroku config:set SECRET_KEY=your-secret
heroku config:set RAZORPAY_KEY_ID=your-key
# ... (set all env vars)

# Deploy
git push heroku main

# Run migrations
heroku run python
>>> from app import app, db
>>> with app.app_context():
>>>     db.create_all()
```

2. **Docker Deployment**
```dockerfile
# Dockerfile (create in Enhanced Backend/)
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000
CMD ["gunicorn", "app:app", "--bind", "0.0.0.0:5000", "--workers", "4"]
```

Build and run:
```bash
docker build -t marketwise-backend .
docker run -p 5000:5000 --env-file .env marketwise-backend
```

### Frontend Deployment (Netlify/Vercel/Cloudflare Pages)

1. **Netlify Example**
```bash
# Install Netlify CLI
npm install -g netlify-cli

# Deploy
cd "Enhanced Frontend"
netlify deploy --prod
```

2. **Update CORS**

In backend `app.py`, update CORS origins:
```python
CORS(app, resources={r"/*": {"origins": [
    "http://localhost:8080",
    "https://your-frontend-domain.com"
]}}, supports_credentials=True)
```

---

## 🔐 Security Best Practices

1. **Never commit `.env` file** - Add to `.gitignore`
2. **Use strong SECRET_KEY** - Generate with `python -c "import secrets; print(secrets.token_hex(32))"`
3. **Enable HTTPS** in production
4. **Rate limiting** - Add Flask-Limiter
5. **Input validation** - Always validate user inputs
6. **Encrypt sensitive data** - Demat credentials, API keys
7. **Regular security audits**
8. **Keep dependencies updated** - `pip list --outdated`

---

## 📊 Usage Examples

### 1. Register a New User
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "phone_number": "+919876543210",
    "password": "SecurePass123!",
    "full_name": "John Doe"
  }'
```

### 2. Login
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "identifier": "user@example.com",
    "password": "SecurePass123!"
  }'
```

### 3. Get SIP Recommendation
```bash
curl -X POST http://localhost:5000/api/sip/portfolio-recommendation \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "monthly_budget": 10000,
    "risk_profile": "moderate"
  }'
```

### 4. Enable Auto-Trading
```bash
curl -X POST http://localhost:5000/api/demat/connect \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "broker": "zerodha",
    "credentials": {
      "api_key": "your_key",
      "api_secret": "your_secret",
      "user_id": "your_user_id"
    }
  }'
```

---

## 🎯 Unique Selling Points (USPs)

### 🇮🇳 **Designed Specifically for Indian Market**
- NSE/BSE integration
- INR-based calculations
- Indian tax considerations
- Supports Indian Demat accounts
- Indian phone number authentication

### 🤖 **First AI Auto-Trading Platform for Retail Investors**
- No coding required
- Smart risk management
- Transparent decision-making
- Learn from AI's trades

### 💰 **Revolutionary SIP Recommendation System**
- Analyzes 1000+ stocks across all caps
- Personalized portfolio creation
- Scientific scoring methodology
- Expected returns projection

### 📚 **Free Educational Content**
- Learn while you invest
- From basics to advanced
- Video tutorials
- Market insights

### 🔄 **24/7 Market Monitoring**
- Never miss opportunities
- Real-time alerts
- Automatic execution
- Peace of mind

---

## 🛣️ Roadmap

### Phase 1 (Current) ✅
- [x] Authentication system
- [x] Subscription plans
- [x] AI trading agent
- [x] SIP recommendations
- [x] Basic dashboard

### Phase 2 (Next 3 months) 🚧
- [ ] Mobile app (React Native)
- [ ] Advanced charting tools
- [ ] Social trading features
- [ ] Backtesting platform
- [ ] Options trading support

### Phase 3 (6 months) 📅
- [ ] Mutual fund integration
- [ ] Crypto trading
- [ ] Margin trading
- [ ] API for algo traders
- [ ] WhatsApp bot integration

---

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📝 License

This project is proprietary. Contact the authors for licensing.

---

## 👥 Team

- **Atharva Arjunwadkar** - Core Developer
- **Laveen Chordia** - AI/ML Engineer
- **Shankar Ramavat** - Backend Developer
- **Devashish Dhope** - Frontend Developer

**Team Techtonic - Fusion Hackathon 2025 Winners** 🏆

---

## 📞 Support

- **Email**: support@marketwise.in
- **Discord**: [Join our community](#)
- **Documentation**: [docs.marketwise.in](#)
- **Status Page**: [status.marketwise.in](#)

---

## ⚠️ Disclaimer

**Investment Disclaimer**: Stock market investments are subject to market risks. Past performance is not indicative of future results. The AI trading agent and SIP recommendations are for informational purposes only and should not be considered as financial advice. Users should conduct their own research or consult with a certified financial advisor before making investment decisions.

---

## 🙏 Acknowledgments

- Zerodha for their excellent Kite Connect API
- NSE and BSE for market data
- Open-source community for amazing libraries
- Our users for valuable feedback

---

**Made with ❤️ in India for Indian Investors**

🚀 **[Visit MarketWise](https://marketwise.in)** | 📱 **Download App** | 📧 **Contact Us**
