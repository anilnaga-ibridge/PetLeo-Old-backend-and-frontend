from ServiceProvider.auth_utils.generateAndVerifyToken import TokenGenerator
from django.core.cache import cache


def generate_jwt_token(user):
    token_gen = TokenGenerator()
    user_data = {
        'id': user.id,
        'email': getattr(user, 'email', '') or '',
        'contact': getattr(user, 'contact', ''),
        'user_role': user.user_role,
    }
    token = token_gen.create_access_token(user_data)

    # ✅ Store token hash in cache
    token_hash = token_gen.get_token_hash(token)
    cache.set(token_hash, True, timeout=60 * token_gen.ACCESS_TOKEN_EXPIRE_MINUTES)

    return token
