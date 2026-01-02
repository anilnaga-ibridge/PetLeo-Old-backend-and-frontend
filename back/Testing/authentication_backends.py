from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend
from django.core.exceptions import MultipleObjectsReturned


User = get_user_model()

class TokenAuthBackend(ModelBackend):
    def authenticate(self, request, token=None, **kwargs):
        try:
            user = User.objects.get(token=token)
            if user.is_token_valid(token):
                return user
            return None
        except User.DoesNotExist:
            return None
    
    def get_user(self, user_id):
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None
    

class ContactOTPBackend(ModelBackend):
    
    def authenticate(self, request, contact=None, otp=None, **kwargs):
        try:
            # Get user by contact (should be unique) and check OTP
            user = User.objects.get(contact=contact)
            if user.otp == otp and user.is_otp_valid(otp):
                return user
            return None
        except User.DoesNotExist:
            return None
        except MultipleObjectsReturned:
            # Handle case where contact isn't unique (shouldn't happen if contact is unique)
            users = User.objects.filter(contact=contact)
            for user in users:
                if user.otp == otp and user.is_otp_valid(otp):
                    return user
            return None