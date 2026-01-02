from functools import wraps
from rest_framework.response import Response
from rest_framework import status
from ServiceProvider.models import MainUser

def token_required(view_func):
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        auth_token = request.META.get('HTTP_AUTHORIZATION', '').split(' ')[-1]
        
        if not auth_token:
            return Response(
                {'error': 'Authentication token required'}, 
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        try:
            user = MainUser.objects.get(auth_token=auth_token)
            if not user.is_token_valid(auth_token):
                return Response(
                    {'error': 'Invalid or expired token'}, 
                    status=status.HTTP_401_UNAUTHORIZED
                )
            request.user = user
        except MainUser.DoesNotExist:
            return Response(
                {'error': 'Invalid token'}, 
                status=status.HTTP_401_UNAUTHORIZED
            )
            
        return view_func(request, *args, **kwargs)
    return wrapped_view