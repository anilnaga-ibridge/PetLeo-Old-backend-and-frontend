from rest_framework import serializers
from MainApp.models import MainUser, Service


class MainUserRegistrationSerializer(serializers.ModelSerializer):
    fullname = serializers.CharField(max_length=100, required=True)
    contact = serializers.CharField(max_length=10, required=True)
    email = serializers.EmailField(required=True)
    age = serializers.CharField(required=True)
    gender = serializers.CharField(required=True)
    id = serializers.UUIDField(read_only=True)
    role = serializers.CharField(read_only=True)
    user_role = serializers.CharField(default='service_provider')
    token = serializers.CharField(read_only=True)
    otp_created_at = serializers.DateTimeField(read_only=True)
    otp_expiry = serializers.DateTimeField(read_only=True)
    is_verified = serializers.BooleanField(default=False)
    is_media_verified = serializers.BooleanField(default=False)
    is_organization_verified = serializers.BooleanField(default=False)
    id_card_front = serializers.FileField(required=False)
    id_card_back = serializers.FileField(required=False)
    organization_name = serializers.CharField(max_length=100, required=False)
    organizationEmail = serializers.EmailField(required=False)
    organization_type = serializers.CharField(max_length=100, required=False)
    business_registration_document = serializers.FileField(required=False)
    address = serializers.JSONField(required=False)
    services = serializers.CharField(required=False)

    class Meta:
        model = MainUser
        # fields = ['fullname', 'email', 'contact', 'services', 'password', 'role', 'id', 'user_role', 'otp_created_at',
        #           'otp_expiry', 'token']
        fields = '__all__'
        extra_kwargs = {
            'otp': {'write_only': True},
            'password': {'write_only': True}
        }
