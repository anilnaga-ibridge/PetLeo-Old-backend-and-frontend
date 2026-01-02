from django.utils import timezone
from django.contrib.auth.hashers import make_password
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from Veterinary.models import Veterinarian

class VeterinarianSetPasswordSerializer(serializers.Serializer):
    token = serializers.CharField(required=True)
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    confirm_password = serializers.CharField(write_only=True, required=True)

    def validate(self, data):
        if data['password'] != data['confirm_password']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return data

    def validate_token(self, value):
        try:
            veterinarian = Veterinarian.objects.get(reset_password_token=value)
            if veterinarian.reset_password_expiry < timezone.now():
                raise serializers.ValidationError("Token has expired.")
        except Veterinarian.DoesNotExist:
            raise serializers.ValidationError("Invalid token.")
        return value

    def save(self, **kwargs):
        token = self.validated_data['token']
        password = self.validated_data['password']
        
        veterinarian = Veterinarian.objects.get(reset_password_token=token)
        veterinarian.password = make_password(password)  # Hash the password
        veterinarian.is_password_created = True
        veterinarian.reset_password_token = None
        veterinarian.reset_password_expiry = None
        veterinarian.save()
        return veterinarian
