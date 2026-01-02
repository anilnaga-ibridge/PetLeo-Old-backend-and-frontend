# conf/authentication.py
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from conf import settings
from ServiceProvider.models import MainUser
from SuperAdmin.models import SuperAdmin
import jwt
from datetime import datetime, timedelta


class CustomJWTAuthentication(BaseAuthentication):
    def authenticate(self, request):
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return None

        try:
            token = auth_header.split(' ')[1]
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
            
            # Get user details from token
            user_data = payload.get('user', {})
            # Use 'id' as per generate_jwt_token
            user_id = user_data.get('id') 
            user_role = user_data.get('role')

            if not user_id:
                raise AuthenticationFailed('Invalid token payload: user ID missing')

            # Try to get user from both models
            try:
                # Ensure 'superAdmin' in payload matches 'super_admin' check here
                if user_role == 'superAdmin': # Changed to match generate_jwt_token
                    user = SuperAdmin.objects.get(id=user_id)
                else:
                    user = MainUser.objects.get(id=user_id)
            except (MainUser.DoesNotExist, SuperAdmin.DoesNotExist):
                raise AuthenticationFailed('User not found')

            return (user, None)

        except jwt.ExpiredSignatureError:
            raise AuthenticationFailed('Token has expired')
        except jwt.InvalidTokenError:
            raise AuthenticationFailed('Invalid token')
        except Exception as e:
            # Catching generic Exception is usually not recommended,
            # but for debugging, it's okay. Refine later.
            raise AuthenticationFailed(f"Authentication error: {str(e)}")
    
    
def generate_jwt_token(user):
    """Generate JWT token for user"""
    expiration = datetime.now() + timedelta(days=180)
    
    # Determine user type
    is_super_admin = isinstance(user, SuperAdmin)
    
    payload = {
        'user': {
            'id': str(user.id),
            'email': getattr(user, 'email', None),
            # Ensure consistency: 'superAdmin' for super admin, or adjust CustomJWTAuthentication
            'role': 'superAdmin' if is_super_admin else getattr(user, 'role', None), 
            'fullName': getattr(user, 'fullName', None) if not is_super_admin else None
        },
        'exp': expiration,
        'iat': datetime.now()
    }
    
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')
    return f"Bearer {token}"