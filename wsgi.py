"""
WhatsApp OTP API - WSGI Entry Point
Developer: @FarhanXMods
Version: 3.0
Features:
- Real WhatsApp OTP verification
- Daily limits: 1 OTP per user
- Owner: @FarhanXMods (Unlimited access)
- Owner numbers: +919003753212, +919876543210
"""

from app import app
import os

# WSGI application for production servers (Gunicorn, uWSGI, etc.)
application = app

# Configuration for production
if not os.environ.get('FLASK_DEBUG'):
    # Production settings
    application.config['DEBUG'] = False
    application.config['TESTING'] = False

if __name__ == '__main__':
    """
    Local development server
    Run with: python wsgi.py
    """
    print("=" * 70)
    print("🚀 WhatsApp OTP API - WSGI Server")
    print("👨‍💻 Developer: @FarhanXMods")
    print("=" * 70)
    print("✅ Real WhatsApp OTP Verification")
    print("✅ Daily Limits: 1 per user | Owner: Unlimited")
    print("✅ Owner Numbers: +919003753212, +919876543210")
    print("-" * 70)
    print("📌 Server starting...")
    print("📌 Local: http://localhost:5000")
    print("📌 Network: http://0.0.0.0:5000")
    print("=" * 70)
    
    # Run local development server
    app.run(
        host='0.0.0.0',      # Listen on all interfaces
        port=5000,            # Default port
        debug=True,           # Debug mode (disable in production)
        threaded=True         # Handle multiple requests
    )