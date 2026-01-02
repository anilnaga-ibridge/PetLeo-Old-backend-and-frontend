from rest_framework import serializers

from ..models import MainUser


class ServiceProviderSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=False)
    contact = serializers.CharField(required=False)
    contactName = serializers.CharField(required=False)
    id = serializers.UUIDField(required=False)
    is_verified = serializers.BooleanField(required=False)
    otp_created_at = serializers.DateTimeField(required=False)
    otp_expiry = serializers.DateTimeField(required=False)
    role = serializers.CharField(default='admin')
    user_role = serializers.CharField(default='serviceProvider')
    avatar = serializers.FileField(required=False)
    avatar_size = serializers.CharField(required=False)
    # services = ServiceSerializer(many=True, read_only=True)
    is_email_verified = serializers.BooleanField(required=False)
    is_businessOverview_verified = serializers.BooleanField(required=False)
    is_businessDetails_verified = serializers.BooleanField(required=False)
    is_documents_verified = serializers.BooleanField(required=False)
    is_allFields_verified = serializers.BooleanField(required=False)
    is_logged_in = serializers.BooleanField(required=False)
    status = serializers.CharField(required=False)
    plan = serializers.CharField(required=False)

    class Meta:
        model = MainUser
        fields = ('id', 'is_verified', 'role', 'contact', 'contactName', 'email', 'role', 'user_role',
                  'is_email_verified', 'is_businessOverview_verified', 'is_businessDetails_verified',
                  'is_allFields_verified', 'is_documents_verified',
                  'otp_created_at', 'otp_expiry', 'is_logged_in', 'status', 'plan', 'avatar', 'avatar_size')
