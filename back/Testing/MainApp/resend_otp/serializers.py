from rest_framework import serializers
from ..models import MainUser


class ResendOTPSerializer(serializers.Serializer):
    contact = serializers.CharField(required=True)