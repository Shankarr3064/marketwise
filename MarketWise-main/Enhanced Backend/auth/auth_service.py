"""
Authentication Service for MarketWise
Supports Indian phone numbers (+91) and email-based authentication
"""
import re
import jwt
import phonenumbers
from datetime import datetime, timedelta
from email_validator import validate_email, EmailNotValidError
from flask import current_app
from models.user import db, User


class AuthService:
    """Handle user authentication and validation"""
    
    @staticmethod
    def validate_indian_phone(phone_number):
        """
        Validate Indian phone number
        Accepts formats: +919876543210, 919876543210, 9876543210
        """
        try:
            # Remove spaces and hyphens
            phone = phone_number.replace(' ', '').replace('-', '')
            
            # Add +91 if not present
            if not phone.startswith('+'):
                if not phone.startswith('91'):
                    phone = '+91' + phone
                else:
                    phone = '+' + phone
            
            # Parse and validate
            parsed = phonenumbers.parse(phone, "IN")
            if not phonenumbers.is_valid_number(parsed):
                return None, "Invalid Indian phone number"
            
            # Return in standard format
            return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164), None
        
        except Exception as e:
            return None, f"Phone validation error: {str(e)}"
    
    @staticmethod
    def validate_email_address(email):
        """Validate email address"""
        try:
            valid = validate_email(email)
            return valid.email, None
        except EmailNotValidError as e:
            return None, str(e)
    
    @staticmethod
    def validate_password(password):
        """
        Validate password strength
        Requirements: 8+ chars, 1 uppercase, 1 lowercase, 1 number, 1 special char
        """
        if len(password) < 8:
            return False, "Password must be at least 8 characters long"
        
        if not re.search(r'[A-Z]', password):
            return False, "Password must contain at least one uppercase letter"
        
        if not re.search(r'[a-z]', password):
            return False, "Password must contain at least one lowercase letter"
        
        if not re.search(r'\d', password):
            return False, "Password must contain at least one number"
        
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            return False, "Password must contain at least one special character"
        
        return True, "Password is valid"
    
    @staticmethod
    def register_user(email, phone_number, password, full_name=None):
        """Register a new user"""
        # Validate email
        valid_email, email_error = AuthService.validate_email_address(email)
        if not valid_email:
            return None, f"Invalid email: {email_error}"
        
        # Validate phone
        valid_phone, phone_error = AuthService.validate_indian_phone(phone_number)
        if not valid_phone:
            return None, f"Invalid phone: {phone_error}"
        
        # Validate password
        is_valid_pwd, pwd_error = AuthService.validate_password(password)
        if not is_valid_pwd:
            return None, pwd_error
        
        # Check if user already exists
        if User.query.filter_by(email=valid_email).first():
            return None, "Email already registered"
        
        if User.query.filter_by(phone_number=valid_phone).first():
            return None, "Phone number already registered"
        
        # Create user
        try:
            user = User(
                email=valid_email,
                phone_number=valid_phone,
                full_name=full_name,
                subscription_tier='free'
            )
            user.set_password(password)
            
            db.session.add(user)
            db.session.commit()
            
            return user, None
        
        except Exception as e:
            db.session.rollback()
            return None, f"Registration failed: {str(e)}"
    
    @staticmethod
    def login_user(identifier, password):
        """
        Login user with email or phone number
        identifier can be email or phone
        """
        user = None
        
        # Try to find by email first
        if '@' in identifier:
            user = User.query.filter_by(email=identifier).first()
        else:
            # Try phone number
            valid_phone, _ = AuthService.validate_indian_phone(identifier)
            if valid_phone:
                user = User.query.filter_by(phone_number=valid_phone).first()
        
        if not user:
            return None, None, "User not found"
        
        if not user.is_active:
            return None, None, "Account is deactivated"
        
        if not user.check_password(password):
            return None, None, "Invalid password"
        
        # Update last login
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        # Generate tokens
        access_token = AuthService.generate_access_token(user.id)
        refresh_token = AuthService.generate_refresh_token(user.id)
        
        return user, {'access_token': access_token, 'refresh_token': refresh_token}, None
    
    @staticmethod
    def generate_access_token(user_id, expires_delta=None):
        """Generate JWT access token (short-lived)"""
        if expires_delta is None:
            expires_delta = timedelta(hours=24)
        
        expire = datetime.utcnow() + expires_delta
        
        payload = {
            'user_id': user_id,
            'exp': expire,
            'iat': datetime.utcnow(),
            'type': 'access'
        }
        
        return jwt.encode(payload, current_app.config['SECRET_KEY'], algorithm='HS256')
    
    @staticmethod
    def generate_refresh_token(user_id, expires_delta=None):
        """Generate JWT refresh token (long-lived)"""
        if expires_delta is None:
            expires_delta = timedelta(days=30)
        
        expire = datetime.utcnow() + expires_delta
        
        payload = {
            'user_id': user_id,
            'exp': expire,
            'iat': datetime.utcnow(),
            'type': 'refresh'
        }
        
        return jwt.encode(payload, current_app.config['SECRET_KEY'], algorithm='HS256')
    
    @staticmethod
    def verify_token(token):
        """Verify JWT token and return user_id"""
        try:
            payload = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
            return payload.get('user_id'), None
        except jwt.ExpiredSignatureError:
            return None, "Token has expired"
        except jwt.InvalidTokenError:
            return None, "Invalid token"
    
    @staticmethod
    def refresh_access_token(refresh_token):
        """Generate new access token from refresh token"""
        user_id, error = AuthService.verify_token(refresh_token)
        if error:
            return None, error
        
        user = User.query.get(user_id)
        if not user or not user.is_active:
            return None, "User not found or inactive"
        
        new_access_token = AuthService.generate_access_token(user_id)
        return new_access_token, None


class OTPService:
    """Handle OTP generation and validation for phone/email verification"""
    
    # In production, store OTPs in Redis with expiry
    _otp_store = {}  # {identifier: {'otp': '123456', 'expires': datetime, 'attempts': 0}}
    
    @staticmethod
    def generate_otp(identifier, length=6):
        """Generate OTP for phone or email"""
        import random
        otp = ''.join([str(random.randint(0, 9)) for _ in range(length)])
        
        OTPService._otp_store[identifier] = {
            'otp': otp,
            'expires': datetime.utcnow() + timedelta(minutes=10),
            'attempts': 0
        }
        
        return otp
    
    @staticmethod
    def verify_otp(identifier, otp):
        """Verify OTP"""
        if identifier not in OTPService._otp_store:
            return False, "OTP not found or expired"
        
        stored = OTPService._otp_store[identifier]
        
        if datetime.utcnow() > stored['expires']:
            del OTPService._otp_store[identifier]
            return False, "OTP expired"
        
        if stored['attempts'] >= 3:
            del OTPService._otp_store[identifier]
            return False, "Too many attempts"
        
        if stored['otp'] != otp:
            stored['attempts'] += 1
            return False, "Invalid OTP"
        
        # OTP verified, remove from store
        del OTPService._otp_store[identifier]
        return True, "OTP verified successfully"
    
    @staticmethod
    def send_sms_otp(phone_number, otp):
        """
        Send OTP via SMS (integrate with SMS gateway)
        Popular Indian SMS gateways: MSG91, TextLocal, Twilio
        """
        # TODO: Integrate with SMS gateway
        print(f"SMS OTP to {phone_number}: {otp}")
        return True
    
    @staticmethod
    def send_email_otp(email, otp):
        """Send OTP via email"""
        # TODO: Integrate with email service
        print(f"Email OTP to {email}: {otp}")
        return True
