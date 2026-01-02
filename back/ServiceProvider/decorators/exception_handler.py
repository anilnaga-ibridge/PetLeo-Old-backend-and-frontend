from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework.exceptions import AuthenticationFailed, NotAuthenticated, PermissionDenied
from rest_framework import status
import logging

logger = logging.getLogger(__name__)

def custom_exception_handler(exc, context):
    # Log the exception (optional)
    logger.warning(f"[AUTH ERROR] {str(exc)} from {context['view'].__class__.__name__}")

    response = exception_handler(exc, context)

    if isinstance(exc, (AuthenticationFailed, NotAuthenticated, PermissionDenied)):
        return Response({
            'success': False,
            'detail': 'Unauthorized request. Please login again.',
            'error': str(exc),
        }, status=status.HTTP_401_UNAUTHORIZED)

    return response
