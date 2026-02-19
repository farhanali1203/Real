"""
WhatsApp OTP API - Vercel Serverless Handler
Developer: @FarhanXMods
Version: 3.0
"""

from app import app

# Vercel serverless function handler
def handler(request, context):
    """
    Vercel serverless handler for WhatsApp OTP API
    """
    return app(request)


# For local testing with Vercel CLI
if __name__ == "__main__":
    app.run()