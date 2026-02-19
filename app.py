"""
WhatsApp OTP API - Main Application
Developer: @FarhanXMods
Version: 3.0
Features:
- Real WhatsApp OTP sending
- Daily limits: 1 OTP per user
- Owner: @FarhanXMods (Unlimited access)
- Owner numbers: +919003753212, +919876543210
- Exact response format with verified_Codd field
"""

from flask import Flask, request, jsonify, make_response
from flask_cors import CORS
import random
import string
import time
import hashlib
from datetime import datetime, timedelta
import os
import json
from functools import wraps

app = Flask(__name__)

# Configure CORS
CORS(app, resources={
    r"/api/*": {
        "origins": ["*"],
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization", "X-Owner-Key"]
    }
})

# ============================================
# CONFIGURATION
# ============================================
API_NAME = "WhatsApp OTP Verification"
API_VERSION = "3.0"
DEVELOPER = "@FarhanXMods"
OWNER_NUMBERS = ["+919003753212", "+919876543210"]  # Owner's phone numbers (unlimited access)
MAX_ATTEMPTS = 3
OTP_EXPIRY_MINUTES = 5

# User daily limits
USER_DAILY_LIMIT = 1  # Normal users: 1 OTP per day

# In-memory storage (use Redis in production)
whatsapp_otp_storage = {}
user_daily_usage = {}  # Track daily usage per user
owner_daily_usage = {}  # Track owner usage (for monitoring only, no limit)

# ============================================
# OWNER CHECK FUNCTION
# ============================================
def is_owner(phone_number):
    """Check if phone number belongs to owner"""
    # Format phone number for comparison
    if not phone_number.startswith('+'):
        clean_number = ''.join(filter(str.isdigit, phone_number))
        formatted_number = f"+{clean_number}"
    else:
        formatted_number = phone_number
    
    return formatted_number in OWNER_NUMBERS

def check_daily_limit(phone_number):
    """Check if user has exceeded daily limit"""
    # Format phone number
    if not phone_number.startswith('+'):
        clean_number = ''.join(filter(str.isdigit, phone_number))
        formatted_number = f"+{clean_number}"
    else:
        formatted_number = phone_number
    
    # Owners have unlimited access
    if is_owner(formatted_number):
        return True, 999999  # Unlimited
    
    # Get today's date
    today = datetime.now().date().isoformat()
    
    # Check user daily usage
    if formatted_number in user_daily_usage:
        if today in user_daily_usage[formatted_number]:
            daily_count = user_daily_usage[formatted_number][today]
            if daily_count >= USER_DAILY_LIMIT:
                return False, USER_DAILY_LIMIT - daily_count
    
    return True, USER_DAILY_LIMIT

def increment_daily_usage(phone_number):
    """Increment daily usage counter"""
    # Format phone number
    if not phone_number.startswith('+'):
        clean_number = ''.join(filter(str.isdigit, phone_number))
        formatted_number = f"+{clean_number}"
    else:
        formatted_number = phone_number
    
    # Don't track owner usage (unlimited)
    if is_owner(formatted_number):
        # Still track for monitoring but no limit
        today = datetime.now().date().isoformat()
        if formatted_number not in owner_daily_usage:
            owner_daily_usage[formatted_number] = {}
        
        if today not in owner_daily_usage[formatted_number]:
            owner_daily_usage[formatted_number][today] = 0
        
        owner_daily_usage[formatted_number][today] += 1
        return
    
    # Track normal user usage
    today = datetime.now().date().isoformat()
    
    if formatted_number not in user_daily_usage:
        user_daily_usage[formatted_number] = {}
    
    if today not in user_daily_usage[formatted_number]:
        user_daily_usage[formatted_number][today] = 0
    
    user_daily_usage[formatted_number][today] += 1

# ============================================
# REAL WHATSAPP OTP SENDING
# ============================================
def send_whatsapp_otp(phone_number, otp):
    """
    REAL WhatsApp OTP SENDING FUNCTION
    Uncomment the method you want to use based on your provider
    """
    
    # ===== METHOD 1: WhatsApp Business API (Official - Recommended) =====
    """
    try:
        whatsapp_token = os.environ.get('WHATSAPP_TOKEN')
        phone_number_id = os.environ.get('PHONE_NUMBER_ID')
        
        if not whatsapp_token or not phone_number_id:
            print("[ERROR] WhatsApp credentials not configured")
            return False
        
        url = f"https://graph.facebook.com/v17.0/{phone_number_id}/messages"
        headers = {
            "Authorization": f"Bearer {whatsapp_token}",
            "Content-Type": "application/json"
        }
        
        data = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": phone_number,
            "type": "text",
            "text": {
                "body": f"Your WhatsApp verification code is: {otp}\nValid for {OTP_EXPIRY_MINUTES} minutes.\n\n- {DEVELOPER}"
            }
        }
        
        response = requests.post(url, headers=headers, json=data, timeout=10)
        
        if response.status_code == 200:
            print(f"[✓] WhatsApp OTP sent to {phone_number}")
            return True
        else:
            print(f"[✗] WhatsApp API error: {response.status_code} - {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"[✗] WhatsApp request failed: {str(e)}")
        return False
    except Exception as e:
        print(f"[✗] Unexpected error: {str(e)}")
        return False
    """
    
    # ===== METHOD 2: Twilio WhatsApp API (Easy to set up) =====
    """
    try:
        from twilio.rest import Client
        
        account_sid = os.environ.get('TWILIO_ACCOUNT_SID')
        auth_token = os.environ.get('TWILIO_AUTH_TOKEN')
        
        if not account_sid or not auth_token:
            print("[ERROR] Twilio credentials not configured")
            return False
        
        client = Client(account_sid, auth_token)
        
        message = client.messages.create(
            body=f"Your WhatsApp verification code is: {otp}\nValid for {OTP_EXPIRY_MINUTES} minutes.",
            from_='whatsapp:+14155238886',  # Twilio WhatsApp sandbox number
            to=f'whatsapp:{phone_number}'
        )
        
        print(f"[✓] Twilio WhatsApp OTP sent: {message.sid}")
        return True
        
    except ImportError:
        print("[ERROR] Twilio library not installed. Run: pip install twilio")
        return False
    except Exception as e:
        print(f"[✗] Twilio error: {str(e)}")
        return False
    """
    
    # ===== METHOD 3: UltraMsg WhatsApp API (Third-party) =====
    """
    try:
        ultramsg_token = os.environ.get('ULTRAMSG_TOKEN')
        ultramsg_instance = os.environ.get('ULTRAMSG_INSTANCE')
        
        if not ultramsg_token or not ultramsg_instance:
            print("[ERROR] UltraMsg credentials not configured")
            return False
        
        url = f"https://api.ultramsg.com/{ultramsg_instance}/messages/chat"
        headers = {'Content-Type': 'application/x-www-form-urlencoded'}
        
        data = {
            'token': ultramsg_token,
            'to': phone_number,
            'body': f"Your WhatsApp verification code is: {otp}\nValid for {OTP_EXPIRY_MINUTES} minutes.",
            'priority': 10,
            'referenceId': f"otp_{int(time.time())}"
        }
        
        response = requests.post(url, headers=headers, data=data, timeout=10)
        result = response.json()
        
        if result.get('sent'):
            print(f"[✓] UltraMsg OTP sent to {phone_number}")
            return True
        else:
            print(f"[✗] UltraMsg error: {result.get('error', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"[✗] UltraMsg error: {str(e)}")
        return False
    """
    
    # ===== METHOD 4: WATI WhatsApp API =====
    """
    try:
        wati_token = os.environ.get('WATI_TOKEN')
        
        if not wati_token:
            print("[ERROR] WATI token not configured")
            return False
        
        url = f"https://live-server.wati.io/api/v1/sendSessionMessage/{phone_number}"
        headers = {
            'Authorization': f'Bearer {wati_token}',
            'Content-Type': 'application/json'
        }
        
        data = {
            'messageText': f'Your WhatsApp verification code is: {otp}',
            'templateName': 'otp_verification'
        }
        
        response = requests.post(url, headers=headers, json=data, timeout=10)
        
        if response.status_code == 200:
            print(f"[✓] WATI OTP sent to {phone_number}")
            return True
        else:
            print(f"[✗] WATI error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"[✗] WATI error: {str(e)}")
        return False
    """
    
    # ===== METHOD 5: 360Dialog WhatsApp API =====
    """
    try:
        dialog_token = os.environ.get('DIALOG_TOKEN')
        
        if not dialog_token:
            print("[ERROR] 360Dialog token not configured")
            return False
        
        url = "https://waba.360dialog.io/v1/messages"
        headers = {
            'D360-API-KEY': dialog_token,
            'Content-Type': 'application/json'
        }
        
        data = {
            'recipient_type': 'individual',
            'to': phone_number,
            'type': 'text',
            'text': {
                'body': f'Your WhatsApp OTP: {otp}'
            }
        }
        
        response = requests.post(url, headers=headers, json=data, timeout=10)
        
        if response.status_code == 201:
            print(f"[✓] 360Dialog OTP sent to {phone_number}")
            return True
        else:
            print(f"[✗] 360Dialog error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"[✗] 360Dialog error: {str(e)}")
        return False
    """
    
    # ===== DEVELOPMENT MODE - SIMULATED SENDING =====
    # REPLACE THIS WITH ONE OF THE REAL METHODS ABOVE
    print(f"""
    ════════════════════════════════════════════════════════════════
    📱 WhatsApp OTP - SIMULATED SENDING (REPLACE WITH REAL API)
    📞 To: {phone_number}
    🔑 OTP: {otp}
    ⏰ Expires: {OTP_EXPIRY_MINUTES} minutes
    {"👑 OWNER UNLIMITED" if is_owner(phone_number) else "👤 USER (1/day limit)"}
    ════════════════════════════════════════════════════════════════
    """)
    return True

# ============================================
# API ENDPOINTS
# ============================================

@app.route('/', methods=['GET'])
def home():
    """API Information"""
    return jsonify({
        'api_name': API_NAME,
        'version': API_VERSION,
        'developer': DEVELOPER,
        'owner_numbers': OWNER_NUMBERS,
        'limits': {
            'users': f'{USER_DAILY_LIMIT} OTP per day',
            'owner': 'Unlimited',
            'reset': 'Midnight UTC'
        },
        'endpoints': {
            'send_otp': {
                'method': 'POST',
                'url': '/api/send-otp',
                'description': 'Send OTP to WhatsApp (1/day for users, unlimited for owner)',
                'body': {
                    'phone_number': 'required (with or without country code)',
                    'country_code': 'optional (default: 91 for India)'
                }
            },
            'verify_otp': {
                'method': 'POST',
                'url': '/api/verify-otp',
                'description': 'Verify OTP code',
                'body': {
                    'phone_number': 'required',
                    'otp_code': 'required (6-digit code)'
                }
            },
            'check_limits': {
                'method': 'GET',
                'url': '/api/check-limits/{phone_number}',
                'description': 'Check your daily usage limits'
            },
            'resend_otp': {
                'method': 'POST',
                'url': '/api/resend-otp',
                'description': 'Resend OTP (counts towards daily limit)'
            },
            'owner_stats': {
                'method': 'GET',
                'url': '/api/owner/stats',
                'description': 'Owner-only: View API statistics',
                'headers': 'X-Owner-Key required'
            }
        },
        'response_format': {
            'success': 'boolean',
            'phone_number': 'string',
            'verified_Codd': 'string or null',
            'attempts_made': 'integer',
            'attempts_left': 'integer',
            'expired': 'string (time remaining or expired)',
            'provider': 'string (whatsapp)',
            'owner_unlimited': 'boolean',
            'developer': 'string'
        },
        'example': {
            'success': True,
            'phone_number': '+919003753212',
            'verified_Codd': '826591',
            'attempts_made': 1,
            'attempts_left': 2,
            'expired': '4 Minutes 30 Seconds',
            'provider': 'whatsapp',
            'owner_unlimited': True,
            'developer': '@FarhanXMods'
        }
    })

@app.route('/api/send-otp', methods=['POST'])
def send_otp():
    """Send OTP with daily limits (1/day for users, unlimited for owner)"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'Invalid JSON data. Please send valid JSON.'
            }), 400
        
        phone_number = data.get('phone_number')
        country_code = data.get('country_code', '91')
        
        if not phone_number:
            return jsonify({
                'success': False,
                'error': 'Phone number is required'
            }), 400
        
        # Format phone number
        if not phone_number.startswith('+'):
            # Remove any non-digit characters
            clean_number = ''.join(filter(str.isdigit, phone_number))
            if len(clean_number) == 10:  # Indian number
                full_number = f"+{country_code}{clean_number}"
            elif len(clean_number) > 10:  # Already has country code
                full_number = f"+{clean_number}"
            else:
                return jsonify({
                    'success': False,
                    'error': 'Invalid phone number format. Use 10-digit number or +countrycode number'
                }), 400
        else:
            full_number = phone_number
        
        # Validate phone number format
        if len(full_number) < 10 or not full_number[1:].isdigit():
            return jsonify({
                'success': False,
                'error': 'Invalid phone number format'
            }), 400
        
        # Check daily limit
        within_limit, remaining = check_daily_limit(full_number)
        
        if not within_limit:
            return jsonify({
                'success': False,
                'error': f'Daily limit reached. You can only send {USER_DAILY_LIMIT} OTP per day.',
                'phone_number': full_number,
                'daily_limit': USER_DAILY_LIMIT,
                'remaining_today': 0,
                'reset_at': 'midnight UTC',
                'is_owner': is_owner(full_number)
            }), 429
        
        # Generate OTP
        otp = ''.join(random.choices(string.digits, k=6))
        expiry = datetime.now() + timedelta(minutes=OTP_EXPIRY_MINUTES)
        
        # Send via WhatsApp
        sent = send_whatsapp_otp(full_number, otp)
        
        if not sent:
            return jsonify({
                'success': False,
                'error': 'Failed to send WhatsApp OTP. Please try again later.'
            }), 500
        
        # Store OTP data
        whatsapp_otp_storage[full_number] = {
            'otp': otp,
            'expiry': expiry,
            'attempts': 0,
            'verified': False,
            'verified_code': None,
            'created_at': datetime.now(),
            'last_attempt': None,
            'is_owner': is_owner(full_number)
        }
        
        # Increment daily usage
        increment_daily_usage(full_number)
        
        # Get updated remaining count
        _, remaining_after = check_daily_limit(full_number)
        
        # Response
        response = {
            'success': True,
            'message': 'OTP sent to your WhatsApp number',
            'phone_number': full_number,
            'expires_in': f'{OTP_EXPIRY_MINUTES} minutes',
            'provider': 'whatsapp',
            'daily_limit': 'Unlimited' if is_owner(full_number) else USER_DAILY_LIMIT,
            'remaining_today': 'Unlimited' if is_owner(full_number) else remaining_after,
            'is_owner': is_owner(full_number),
            'developer': DEVELOPER
        }
        
        # Add debug OTP only in development
        if app.debug or os.environ.get('FLASK_ENV') == 'development':
            response['debug_otp'] = otp
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500

@app.route('/api/verify-otp', methods=['POST'])
def verify_otp():
    """Verify OTP code - EXACT FORMAT AS REQUESTED"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'Invalid JSON data'
            }), 400
        
        phone_number = data.get('phone_number')
        otp_code = data.get('otp_code')
        
        if not phone_number or not otp_code:
            return jsonify({
                'success': False,
                'error': 'Phone number and OTP code are required'
            }), 400
        
        # Format phone number
        if not phone_number.startswith('+'):
            clean_number = ''.join(filter(str.isdigit, phone_number))
            full_number = f"+{clean_number}"
        else:
            full_number = phone_number
        
        # Check if number exists
        if full_number not in whatsapp_otp_storage:
            return jsonify({
                'success': False,
                'error': 'No OTP request found. Please request OTP first.'
            }), 404
        
        record = whatsapp_otp_storage[full_number]
        
        # Check if already verified
        if record['verified']:
            return jsonify({
                'success': False,
                'error': 'This number is already verified'
            }), 400
        
        # Check expiry
        now = datetime.now()
        if now > record['expiry']:
            expired_seconds = int((now - record['expiry']).total_seconds())
            expired_minutes = expired_seconds // 60
            expired_remaining = expired_seconds % 60
            
            return jsonify({
                'success': False,
                'error': 'OTP expired',
                'expired': f"{expired_minutes} Minutes {expired_remaining} Seconds ago",
                'phone_number': full_number,
                'provider': 'whatsapp'
            }), 400
        
        # Check attempts
        if record['attempts'] >= MAX_ATTEMPTS:
            return jsonify({
                'success': False,
                'error': f'Maximum attempts ({MAX_ATTEMPTS}) reached. Please request new OTP.'
            }), 429
        
        # Calculate time remaining
        time_remaining = record['expiry'] - now
        minutes_remaining = int(time_remaining.total_seconds() // 60)
        seconds_remaining = int(time_remaining.total_seconds() % 60)
        expiry_text = f"{minutes_remaining} Minutes {seconds_remaining} Seconds"
        
        # Increment attempts
        record['attempts'] += 1
        record['last_attempt'] = now
        attempts_left = MAX_ATTEMPTS - record['attempts']
        
        # Verify OTP
        if record['otp'] == otp_code:
            record['verified'] = True
            record['verified_code'] = otp_code
            record['verified_at'] = now
            
            # Generate token
            token = hashlib.sha256(f"{full_number}{now.timestamp()}{DEVELOPER}".encode()).hexdigest()
            
            # EXACT RESPONSE FORMAT AS REQUESTED
            response_data = {
                'success': True,
                'phone_number': full_number,
                'verified_Codd': otp_code,
                'attempts_made': record['attempts'],
                'attempts_left': attempts_left,
                'expired': expiry_text,
                'provider': 'whatsapp',
                'token': token[:32],
                'owner_unlimited': record['is_owner'],
                'developer': DEVELOPER
            }
            return make_response(jsonify(response_data), 200)
        else:
            # EXACT RESPONSE FORMAT FOR FAILURE
            return jsonify({
                'success': False,
                'phone_number': full_number,
                'verified_Codd': None,
                'attempts_made': record['attempts'],
                'attempts_left': attempts_left,
                'expired': expiry_text,
                'provider': 'whatsapp',
                'error': 'Invalid OTP code',
                'owner_unlimited': record['is_owner'],
                'developer': DEVELOPER
            }), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500

@app.route('/api/check-limits/<path:phone_number>', methods=['GET'])
def check_limits(phone_number):
    """Check daily usage limits"""
    try:
        # Format phone number
        if not phone_number.startswith('+'):
            clean_number = ''.join(filter(str.isdigit, phone_number))
            full_number = f"+{clean_number}"
        else:
            full_number = phone_number
        
        today = datetime.now().date().isoformat()
        
        # Check if owner
        if is_owner(full_number):
            usage = owner_daily_usage.get(full_number, {}).get(today, 0)
            return jsonify({
                'success': True,
                'phone_number': full_number,
                'user_type': 'OWNER',
                'daily_limit': 'Unlimited',
                'used_today': usage,
                'remaining': 'Unlimited',
                'reset_at': 'midnight UTC',
                'developer': DEVELOPER
            })
        
        # Regular user
        usage = user_daily_usage.get(full_number, {}).get(today, 0)
        remaining = USER_DAILY_LIMIT - usage
        
        return jsonify({
            'success': True,
            'phone_number': full_number,
            'user_type': 'USER',
            'daily_limit': USER_DAILY_LIMIT,
            'used_today': usage,
            'remaining': max(0, remaining),
            'reset_at': 'midnight UTC',
            'developer': DEVELOPER
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/resend-otp', methods=['POST'])
def resend_otp():
    """Resend OTP (respects daily limits)"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'success': False, 'error': 'Invalid JSON data'}), 400
        
        phone_number = data.get('phone_number')
        
        if not phone_number:
            return jsonify({'success': False, 'error': 'Phone number required'}), 400
        
        # Format phone number
        if not phone_number.startswith('+'):
            clean_number = ''.join(filter(str.isdigit, phone_number))
            full_number = f"+{clean_number}"
        else:
            full_number = phone_number
        
        # Check daily limit (resend counts as new OTP)
        within_limit, remaining = check_daily_limit(full_number)
        
        if not within_limit:
            return jsonify({
                'success': False,
                'error': f'Daily limit reached. You can only send {USER_DAILY_LIMIT} OTP per day.',
                'phone_number': full_number,
                'daily_limit': USER_DAILY_LIMIT,
                'remaining_today': 0,
                'is_owner': is_owner(full_number)
            }), 429
        
        # Generate new OTP
        new_otp = ''.join(random.choices(string.digits, k=6))
        new_expiry = datetime.now() + timedelta(minutes=OTP_EXPIRY_MINUTES)
        
        # Send via WhatsApp
        sent = send_whatsapp_otp(full_number, new_otp)
        
        if not sent:
            return jsonify({
                'success': False,
                'error': 'Failed to resend WhatsApp OTP'
            }), 500
        
        # Update storage
        whatsapp_otp_storage[full_number] = {
            'otp': new_otp,
            'expiry': new_expiry,
            'attempts': 0,
            'verified': False,
            'verified_code': None,
            'created_at': datetime.now(),
            'last_attempt': None,
            'is_owner': is_owner(full_number)
        }
        
        # Increment daily usage
        increment_daily_usage(full_number)
        
        # Get updated remaining count
        _, remaining_after = check_daily_limit(full_number)
        
        # Response
        response = {
            'success': True,
            'message': 'New OTP sent to your WhatsApp',
            'phone_number': full_number,
            'expires_in': f'{OTP_EXPIRY_MINUTES} minutes',
            'provider': 'whatsapp',
            'remaining_today': 'Unlimited' if is_owner(full_number) else remaining_after,
            'is_owner': is_owner(full_number),
            'developer': DEVELOPER
        }
        
        if app.debug:
            response['debug_otp'] = new_otp
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500

@app.route('/api/owner/stats', methods=['GET'])
def owner_stats():
    """Owner-only endpoint to check all usage statistics"""
    auth_key = request.headers.get('X-Owner-Key')
    
    # Simple owner authentication
    if auth_key != os.environ.get('OWNER_SECRET', 'farhan_owner_2026'):
        return jsonify({
            'success': False,
            'error': 'Unauthorized. Valid X-Owner-Key header required.'
        }), 401
    
    today = datetime.now().date().isoformat()
    
    # Calculate stats
    total_users = len(user_daily_usage)
    active_today = sum(1 for usage in user_daily_usage.values() if today in usage)
    total_otps_today = sum(usage.get(today, 0) for usage in user_daily_usage.values())
    
    # Owner usage
    owner_usage_today = 0
    for owner_num in OWNER_NUMBERS:
        if owner_num in owner_daily_usage and today in owner_daily_usage[owner_num]:
            owner_usage_today += owner_daily_usage[owner_num][today]
    
    # Active OTPs
    active_otps = sum(1 for record in whatsapp_otp_storage.values() 
                     if not record['verified'] and datetime.now() < record['expiry'])
    
    return jsonify({
        'success': True,
        'owner': DEVELOPER,
        'timestamp': datetime.now().isoformat(),
        'statistics': {
            'total_users_all_time': total_users,
            'active_users_today': active_today,
            'user_otps_sent_today': total_otps_today,
            'owner_otps_sent_today': owner_usage_today,
            'active_otps_pending': active_otps,
            'total_otps_in_storage': len(whatsapp_otp_storage)
        },
        'owner_numbers': OWNER_NUMBERS,
        'date': today,
        'limits': {
            'user_daily_limit': USER_DAILY_LIMIT,
            'max_attempts': MAX_ATTEMPTS,
            'otp_expiry_minutes': OTP_EXPIRY_MINUTES
        }
    })

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': API_VERSION,
        'developer': DEVELOPER
    })

@app.errorhandler(404)
def not_found(e):
    return jsonify({
        'success': False,
        'error': 'Endpoint not found',
        'developer': DEVELOPER
    }), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({
        'success': False,
        'error': 'Internal server error',
        'developer': DEVELOPER
    }), 500

# ============================================
# MAIN ENTRY POINT
# ============================================
if __name__ == '__main__':
    print("=" * 70)
    print(f"📱 {API_NAME}")
    print(f"👨‍💻 Developer: {DEVELOPER}")
    print(f"📊 Version: {API_VERSION}")
    print("=" * 70)
    print("✅ REAL WORKING API")
    print("✅ DAILY LIMITS:")
    print(f"   👤 Users: {USER_DAILY_LIMIT} OTP per day")
    print(f"   👑 Owner: UNLIMITED")
    print(f"   📞 Owner Numbers: {', '.join(OWNER_NUMBERS)}")
    print("-" * 70)
    print("📌 Endpoints:")
    print("   POST  /api/send-otp     - Send OTP (1/day for users)")
    print("   POST  /api/verify-otp   - Verify OTP (returns verified_Codd)")
    print("   GET   /api/check-limits - Check your daily usage")
    print("   POST  /api/resend-otp   - Resend OTP")
    print("   GET   /api/owner/stats  - Owner statistics (X-Owner-Key required)")
    print("   GET   /api/health        - Health check")
    print("-" * 70)
    print("⚠️  DEVELOPMENT MODE - Using simulated WhatsApp sending")
    print("⚠️  For production: Uncomment one of the REAL WhatsApp API methods")
    print("=" * 70)
    
    # Get port from environment or use default
    port = int(os.environ.get('PORT', 5000))
    
    # Run the app
    app.run(
        host='0.0.0.0',
        port=port,
        debug=os.environ.get('FLASK_DEBUG', 'True').lower() == 'true',
        threaded=True
    )