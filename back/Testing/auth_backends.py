# auth_backends.py
from django.contrib.auth import get_user_model
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
import jwt
from django.conf import settings
from datetime import datetime

class SuperAdminAuthBackend(BaseAuthentication):
    """Email/Password authentication for SuperAdmin"""
    
    def authenticate(self, request):
        # Get header prefix with fallback to 'Bearer'
        header_prefix = getattr(settings, 'JWT_AUTH', {}).get('JWT_AUTH_HEADER_PREFIX', 'Bearer')
        auth_header = request.headers.get('Authorization')
        
        if not auth_header or not auth_header.startswith(f"{header_prefix} "):
            return None
            
        try:
            token = auth_header.split(' ')[1]
            payload = jwt.decode(
                token,
                settings.SECRET_KEY,  # Using Django's SECRET_KEY directly
                algorithms=['HS256'],  # Default algorithm
                options={'verify_exp': False}  # No expiration check for SuperAdmin
            )
            
            User = get_user_model()
            user = User.objects.get(
                id=payload['user_id'],
                is_super_admin=True,
                is_active=True
            )
            
            # Verify token matches
            if user.token != token:
                raise AuthenticationFailed('Invalid token')
                
            return (user, None)
            
        except jwt.InvalidTokenError:
            raise AuthenticationFailed('Invalid token')
        except User.DoesNotExist:
            raise AuthenticationFailed('SuperAdmin not found')
        except Exception as e:
            raise AuthenticationFailed(str(e))

class MainUserAuthBackend(BaseAuthentication):
    """Contact/OTP authentication for MainUser"""
    
    def authenticate(self, request):
        # Get header prefix with fallback to 'Bearer'
        header_prefix = getattr(settings, 'JWT_AUTH', {}).get('JWT_AUTH_HEADER_PREFIX', 'Bearer')
        auth_header = request.headers.get('Authorization')
        
        if not auth_header or not auth_header.startswith(f"{header_prefix} "):
            return None
            
        try:
            token = auth_header.split(' ')[1]
            payload = jwt.decode(
                token,
                settings.SECRET_KEY,  # Using Django's SECRET_KEY directly
                algorithms=['HS256']  # Default algorithm
            )
            
            User = get_user_model()
            user = User.objects.get(
                id=payload['user_id'],
                is_main_user=True,
                activity_status='active'
            )
            
            # Verify token matches
            if user.token != token:
                raise AuthenticationFailed('Invalid token')
                
            return (user, None)
            
        except jwt.ExpiredSignatureError:
            raise AuthenticationFailed('Token has expired')
        except jwt.InvalidTokenError:
            raise AuthenticationFailed('Invalid token')
        except User.DoesNotExist:
            raise AuthenticationFailed('User not found or inactive')
        except Exception as e:
            raise AuthenticationFailed(str(e))