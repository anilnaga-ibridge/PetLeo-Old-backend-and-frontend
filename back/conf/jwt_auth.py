import logging
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import AuthenticationFailed
from ServiceProvider.models import  MainUser
from SuperAdmin.models import SuperAdmin
from uuid import UUID

logger = logging.getLogger(__name__)


class CustomJWTAuthentication(JWTAuthentication):
    def get_user(self, validated_token):
        try:
            user_id = validated_token.get('user_id')
            logger.info(f"Extracted user_id from token: {user_id}")

            if isinstance(user_id, str):
                user_id = UUID(user_id)  # Convert to UUID if needed

            # Check MainUser model
            user = MainUser.objects.filter(id=user_id).first()
            if user:
                logger.info(f"User found in MainUser: {user}")
                return user

            # Check SuperAdmin model
            user = SuperAdmin.objects.filter(id=user_id).first()
            if user:
                logger.info(f"User found in SuperAdmin: {user}")
                return user

            logger.error(f"User not found for user_id: {user_id}")
            raise AuthenticationFailed("User not found")

        except (ValueError, TypeError, AuthenticationFailed) as e:
            logger.error(f"Authentication error: {str(e)}")
            raise AuthenticationFailed("Invalid token or user not found")
