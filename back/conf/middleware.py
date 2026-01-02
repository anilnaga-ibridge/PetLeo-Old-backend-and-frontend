import jwt
from django.conf import settings
from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin
from django.contrib.auth.models import AnonymousUser
from ServiceProvider.models import MainUser
import logging

logger = logging.getLogger(__name__)

class JWTAuthenticationMiddleware(MiddlewareMixin):
    def process_request(self, request):
        logger.debug(f"Processing request for path: {request.path}")
        logger.debug(f"Request headers: {dict(request.headers)}")
        
        auth_header = request.headers.get('Authorization')
        logger.debug(f"Authorization header: {auth_header}")
        
        if not auth_header or not auth_header.startswith('Bearer '):
            logger.debug("No valid Authorization header found")
            request.user = AnonymousUser()
            return
            
        try:
            token = auth_header.split(' ')[1]
            logger.debug(f"Token extracted: {token[:10]}...")  # Log first 10 chars only
            
            secret = settings.SECRET_KEY
            decoded = jwt.decode(token, secret, algorithms=["HS256"])
            logger.debug(f"Decoded token payload: {decoded}")
            
            # Extract user_id using get() with default value
            user_id = decoded.get('user_id') or decoded.get('user', {}).get('userId')
            logger.debug(f"Extracted user_id: {user_id}")
            
            if not user_id:
                logger.error("No user_id found in token")
                return JsonResponse({'message': 'Invalid token format'}, status=401)
            
            try:
                user = MainUser.objects.get(user_id=user_id)
                logger.debug(f"Found user: {user.email}")
                request.user = user
            except MainUser.DoesNotExist:
                logger.error(f"No user found for user_id: {user_id}")
                return JsonResponse({'message': 'User not found'}, status=401)
                
        except jwt.ExpiredSignatureError:
            logger.error("Token expired")
            return JsonResponse({'message': 'Token expired'}, status=401)
        except jwt.InvalidTokenError as e:
            logger.error(f"Invalid token error: {str(e)}")
            return JsonResponse({'message': 'Invalid token'}, status=401)
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            return JsonResponse({'message': f'Authentication error: {str(e)}'}, status=401)