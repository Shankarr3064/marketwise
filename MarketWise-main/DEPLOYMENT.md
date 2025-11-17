# 🚀 MarketWise Enhanced - Deployment Guide

Complete step-by-step guide for deploying MarketWise Enhanced to production.

---

## 📋 Pre-Deployment Checklist

- [ ] All environment variables configured
- [ ] Database setup complete
- [ ] Payment gateway accounts created (Razorpay/Stripe)
- [ ] Zerodha Kite API credentials obtained
- [ ] SMS gateway configured
- [ ] Email SMTP configured
- [ ] Domain name purchased (optional)
- [ ] SSL certificate ready

---

## 🖥️ Backend Deployment Options

### Option 1: Heroku (Easiest)

1. **Install Heroku CLI**
```bash
# Mac
brew tap heroku/brew && brew install heroku

# Windows
# Download from https://devcenter.heroku.com/articles/heroku-cli

# Linux
curl https://cli-assets.heroku.com/install.sh | sh
```

2. **Login and Create App**
```bash
heroku login
cd "Enhanced Backend"
heroku create marketwise-api-prod
```

3. **Add PostgreSQL Database**
```bash
heroku addons:create heroku-postgresql:hobby-dev
```

4. **Set Environment Variables**
```bash
heroku config:set SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")
heroku config:set JWT_SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")
heroku config:set RAZORPAY_KEY_ID=your_razorpay_key
heroku config:set RAZORPAY_KEY_SECRET=your_razorpay_secret
heroku config:set ZERODHA_API_KEY=your_zerodha_key
heroku config:set ZERODHA_API_SECRET=your_zerodha_secret
# ... set all other vars
```

5. **Create Procfile**
```bash
echo "web: gunicorn app:app" > Procfile
```

6. **Add gunicorn to requirements.txt**
```bash
echo "gunicorn==21.2.0" >> requirements.txt
```

7. **Deploy**
```bash
git init
git add .
git commit -m "Initial deployment"
heroku git:remote -a marketwise-api-prod
git push heroku main
```

8. **Initialize Database**
```bash
heroku run python
>>> from app import app, db
>>> with app.app_context():
>>>     db.create_all()
>>> exit()
```

9. **Open App**
```bash
heroku open
```

### Option 2: Railway.app

1. **Visit railway.app and login with GitHub**

2. **New Project → Deploy from GitHub**

3. **Select MarketWise repository**

4. **Add PostgreSQL Plugin**

5. **Set Environment Variables** in Railway dashboard

6. **Deploy automatically triggers**

### Option 3: DigitalOcean App Platform

1. **Create DigitalOcean account**

2. **New App → GitHub**

3. **Select repository and branch**

4. **Configure build settings**:
   - Build Command: `pip install -r requirements.txt`
   - Run Command: `gunicorn app:app --bind 0.0.0.0:$PORT`

5. **Add PostgreSQL database**

6. **Set environment variables**

7. **Deploy**

### Option 4: AWS EC2 (Advanced)

1. **Launch EC2 Instance**
```bash
# Amazon Linux 2
sudo yum update -y
sudo yum install python3 python3-pip nginx -y
```

2. **Clone Repository**
```bash
git clone <your-repo>
cd MarketWise-main/"Enhanced Backend"
```

3. **Setup Virtual Environment**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install gunicorn
```

4. **Configure Gunicorn as Service**
```bash
sudo nano /etc/systemd/system/marketwise.service
```

Add:
```ini
[Unit]
Description=MarketWise Backend
After=network.target

[Service]
User=ec2-user
WorkingDirectory=/home/ec2-user/MarketWise-main/Enhanced Backend
Environment="PATH=/home/ec2-user/MarketWise-main/Enhanced Backend/venv/bin"
ExecStart=/home/ec2-user/MarketWise-main/Enhanced Backend/venv/bin/gunicorn --workers 4 --bind 0.0.0.0:5000 app:app

[Install]
WantedBy=multi-user.target
```

5. **Start Service**
```bash
sudo systemctl start marketwise
sudo systemctl enable marketwise
```

6. **Configure Nginx**
```bash
sudo nano /etc/nginx/conf.d/marketwise.conf
```

Add:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

7. **Start Nginx**
```bash
sudo systemctl start nginx
sudo systemctl enable nginx
```

### Option 5: Docker Deployment

1. **Create Dockerfile**
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["gunicorn", "app:app", "--bind", "0.0.0.0:5000", "--workers", "4", "--timeout", "120"]
```

2. **Create docker-compose.yml**
```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "5000:5000"
    environment:
      - DATABASE_URL=postgresql://postgres:password@db:5432/marketwise
    depends_on:
      - db
    env_file:
      - .env

  db:
    image: postgres:14
    environment:
      - POSTGRES_DB=marketwise
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

3. **Build and Run**
```bash
docker-compose up -d
```

---

## 🌐 Frontend Deployment Options

### Option 1: Netlify (Easiest)

1. **Install Netlify CLI**
```bash
npm install -g netlify-cli
```

2. **Deploy**
```bash
cd "Enhanced Frontend"
netlify deploy --prod
```

3. **Follow prompts and get URL**

### Option 2: Vercel

1. **Install Vercel CLI**
```bash
npm install -g vercel
```

2. **Deploy**
```bash
cd "Enhanced Frontend"
vercel --prod
```

### Option 3: Cloudflare Pages

1. **Login to Cloudflare dashboard**

2. **Pages → Create Project**

3. **Connect to GitHub**

4. **Set build settings**:
   - Build command: (leave empty for static site)
   - Output directory: `.`

5. **Deploy**

### Option 4: AWS S3 + CloudFront

1. **Create S3 Bucket**
```bash
aws s3 mb s3://marketwise-frontend
```

2. **Upload Files**
```bash
cd "Enhanced Frontend"
aws s3 sync . s3://marketwise-frontend --acl public-read
```

3. **Enable Static Website Hosting**

4. **Create CloudFront Distribution** for CDN

---

## 🔐 Security Configuration

### 1. Enable HTTPS

**For Heroku**:
- Heroku provides free SSL
- Access via `https://your-app.herokuapp.com`

**For Custom Domain**:
```bash
# Let's Encrypt (Free SSL)
sudo apt-get install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

### 2. Update CORS Settings

In `app.py`:
```python
CORS(app, resources={r"/*": {"origins": [
    "https://your-frontend-domain.com",
    "https://www.your-frontend-domain.com"
]}}, supports_credentials=True)
```

### 3. Set Secure Environment Variables

Never commit `.env` file. Use platform-specific secret management:

**Heroku**:
```bash
heroku config:set KEY=value
```

**AWS**:
Use AWS Secrets Manager or Parameter Store

**Docker**:
Use docker secrets or environment files

### 4. Enable Rate Limiting

Install Flask-Limiter:
```bash
pip install Flask-Limiter
```

Add to `app.py`:
```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

@app.route("/api/auth/login")
@limiter.limit("5 per minute")
def login():
    # ...
```

---

## 📊 Database Migration

### For PostgreSQL

1. **Export from SQLite (if migrating)**
```bash
# Install pgloader
sudo apt-get install pgloader

# Migrate
pgloader sqlite:///marketwise.db postgresql://user:pass@host/dbname
```

2. **Or use Alembic for schema management**
```bash
pip install alembic
alembic init migrations
```

Edit `alembic.ini` and create migration:
```bash
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

---

## 🔄 CI/CD Setup

### GitHub Actions

Create `.github/workflows/deploy.yml`:
```yaml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v2
      
      - name: Setup Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.9
      
      - name: Install dependencies
        run: |
          cd "Enhanced Backend"
          pip install -r requirements.txt
      
      - name: Run tests
        run: |
          cd "Enhanced Backend"
          python -m pytest tests/
      
      - name: Deploy to Heroku
        uses: akhileshns/heroku-deploy@v3.12.12
        with:
          heroku_api_key: ${{secrets.HEROKU_API_KEY}}
          heroku_app_name: "marketwise-api-prod"
          heroku_email: "your@email.com"
```

---

## 📈 Monitoring & Logging

### 1. Application Monitoring

**Sentry (Error Tracking)**
```bash
pip install sentry-sdk[flask]
```

Add to `app.py`:
```python
import sentry_sdk
from sentry_sdk.integrations.flask import FlaskIntegration

sentry_sdk.init(
    dsn="your-sentry-dsn",
    integrations=[FlaskIntegration()],
    traces_sample_rate=1.0
)
```

**New Relic (Performance)**
```bash
pip install newrelic
newrelic-admin generate-config YOUR_LICENSE_KEY newrelic.ini
NEW_RELIC_CONFIG_FILE=newrelic.ini newrelic-admin run-program gunicorn app:app
```

### 2. Log Management

**Papertrail/Loggly**
```python
import logging
from logging.handlers import SysLogHandler

syslog = SysLogHandler(address=('logs.papertrailapp.com', YOUR_PORT))
logger.addHandler(syslog)
```

---

## 🧪 Testing Before Production

1. **Run all tests**
```bash
pytest tests/ -v
```

2. **Test API endpoints**
```bash
# Using curl or Postman
curl -X POST https://your-api.com/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"identifier": "test@example.com", "password": "test123"}'
```

3. **Load testing**
```bash
pip install locust
locust -f tests/load_test.py
```

---

## 🔧 Post-Deployment

1. **Test all features**
   - [ ] User registration
   - [ ] Login
   - [ ] Subscription purchase
   - [ ] Stock predictions
   - [ ] AI trading
   - [ ] SIP recommendations

2. **Monitor logs** for errors

3. **Set up alerts** for critical issues

4. **Create backups**
```bash
# Database backup
pg_dump DATABASE_URL > backup.sql

# Automated backups (cron)
0 2 * * * pg_dump DATABASE_URL > /backups/db_$(date +\%Y\%m\%d).sql
```

5. **Performance optimization**
   - Enable caching (Redis)
   - CDN for static assets
   - Database indexing
   - Query optimization

---

## 🆘 Troubleshooting

### Issue: Database connection error
```bash
# Check DATABASE_URL
heroku config | grep DATABASE

# Test connection
psql DATABASE_URL
```

### Issue: API CORS errors
- Update CORS origins in `app.py`
- Ensure HTTPS on both frontend and backend

### Issue: Payment gateway not working
- Verify Razorpay keys
- Check webhook endpoints
- Test in sandbox mode first

### Issue: High response times
- Add Redis caching
- Optimize database queries
- Scale workers: `heroku ps:scale web=2`

---

## 📞 Support

For deployment issues:
- Email: devops@marketwise.in
- Slack: #deployment channel
- Documentation: https://docs.marketwise.in/deployment

---

**Deployment Checklist Complete! Your MarketWise platform is now live! 🎉**
