# auth_utils.py
import jwt
from datetime import datetime, timedelta
from django.conf import settings

def generate_superadmin_token(user):
    """Generate non-expiring token for SuperAdmin"""
    payload = {
        'user_id': str(user.id),
        'email': user.email,
        'is_super_admin': True,
        'iat': datetime.utcnow().timestamp()
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')

def generate_mainuser_token(user):
    """Generate expiring token for MainUser"""
    payload = {
        'user_id': str(user.id),
        'contact': user.contact,
        'is_main_user': True,
        'exp': datetime.utcnow() + timedelta(days=30),
        'iat': datetime.utcnow()
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')