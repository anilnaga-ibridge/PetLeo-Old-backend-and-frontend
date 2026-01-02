# utils/auth_utils.py

from rest_framework.exceptions import AuthenticationFailed
from ServiceProvider.auth_utils.generateAndVerifyToken import TokenGenerator
from ServiceProvider.models import MainUser
from SuperAdmin.models import SuperAdmin  # adjust the import path as per your project

def get_user_from_token(request):
    """
    Extract user info from the Authorization header token.
    Supports both MainUser and SuperAdmin based on user_role.
    Returns dict: user, user_id, user_role, token_data
    """
    auth_header = request.headers.get('Authorization')

    if not auth_header or not auth_header.startswith('Bearer '):
        raise AuthenticationFailed('Authorization token missing or invalid.')

    token = auth_header.split(' ')[1]
    token_gen = TokenGenerator()

    try:
        payload = token_gen.verify_token(token)
        user_data = payload.get('user_data', {})
        user_id = user_data.get('user_id')
        user_role = (user_data.get('role') or user_data.get('user_role') or '').strip().lower()
        contact = user_data.get('contact')
        email = user_data.get('email', '')

        if not user_id or not user_role:
            raise AuthenticationFailed('Invalid token payload.')

        if user_role == 'superadmin':
            user = SuperAdmin.objects.get(id=user_id)
        else:
            user = MainUser.objects.get(id=user_id)

        return {
            "user": user,
            "user_id": user_id,
            "user_role": user_role,
            "token_data": user_data,
            "contact": contact,
            "email": email,
        }

    except (MainUser.DoesNotExist, SuperAdmin.DoesNotExist):
        raise AuthenticationFailed('User not found.')
