from rest_framework import serializers
from ServiceProvider.models import MainUser


class ResendOTPSerializer(serializers.Serializer):
    contact = serializers.CharField(required=True)
    otp = serializers.CharField(required=False)