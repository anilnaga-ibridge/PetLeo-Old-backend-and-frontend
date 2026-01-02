from datetime import datetime, timedelta
import jwt
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.core.exceptions import ObjectDoesNotExist
from ServiceProvider.models import MainUser
from SuperAdmin.models import SuperAdmin
# from back.Testing.authentication import generate_jwt_token
from conf import settings
    

class GenerateTokenView(APIView):
    permission_classes = []

    def post(self, request):
        user_id = request.data.get('user_id')
        if not user_id:
            return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Try to find user in both models
            try:
                user = MainUser.objects.get(user_id=user_id)
            except MainUser.DoesNotExist:
                user = SuperAdmin.objects.get(user_id=user_id)

            token = generate_jwt_token(user)
            
            # Update user's token field if it exists
            if hasattr(user, 'token'):
                user.token = token
                user.save()

            return Response({
                'token': token,
                'user': {
                    'user_id': user.user_id,
                    'email': getattr(user, 'email', None),
                    'role': getattr(user, 'role', 'super_admin' if isinstance(user, SuperAdmin) else None),
                    'fullName': getattr(user, 'fullName', None) if isinstance(user, MainUser) else None
                }
            })

        except (MainUser.DoesNotExist, SuperAdmin.DoesNotExist):
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        
def generate_jwt_token(user):
    """Generate JWT token for user"""
    expiration = datetime.now() + timedelta(days=180)
    
    # Determine user type
    is_super_admin = isinstance(user, SuperAdmin)
    
    payload = {
        'user': {
            # 'userId': str(user.user_id),
            'id': str(user.id),
            'email': getattr(user, 'email', None),
            'role': 'super_admin' if is_super_admin else getattr(user, 'role', None),
            'fullName': getattr(user, 'fullName', None) if not is_super_admin else None
        },
        'exp': expiration,
        'iat': datetime.now()
    }
    
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')
    return f"Bearer {token}"