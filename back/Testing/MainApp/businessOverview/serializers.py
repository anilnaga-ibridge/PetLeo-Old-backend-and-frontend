from rest_framework import serializers
from ..models import MainUser


class BusinessOverviewSerializer(serializers.Serializer):
    email = serializers.EmailField(required=False)
    contact = serializers.CharField(required=False)
    contactName = serializers.CharField(required=False)
    id = serializers.UUIDField(required=False)
    is_verified = serializers.BooleanField(required=False)
    otp_created_at = serializers.DateTimeField(required=False)
    otp_expiry = serializers.DateTimeField(required=False)
    role = serializers.CharField(default='admin')
    user_role = serializers.CharField(default='serviceProvider')
    # services = ServiceSerializer(many=True, read_only=True)
    is_email_verified = serializers.BooleanField(required=False)
    is_businessOverview_verified = serializers.BooleanField(required=False)
    is_businessDetails_verified = serializers.BooleanField(required=False)
    is_documents_verified = serializers.BooleanField(required=False)
    is_allFields_verified = serializers.BooleanField(required=False)
    # id = serializers.UUIDField(required=True)
    business_type = serializers.CharField(required=True)
    business_category = serializers.CharField(required=True)
    business_description = serializers.CharField(required=True)
    current_step = serializers.CharField(required=False)
    business_pan = serializers.CharField(required=False)
    business_name = serializers.CharField(required=False)
    authorised_signatory_pan = serializers.CharField(required=False)
    pan_owner_name = serializers.CharField(required=False)
    billing_label = serializers.CharField(required=False)
    address = serializers.CharField(required=False)
    pincode = serializers.CharField(required=False)
    landmark = serializers.CharField(required=False)
    city = serializers.CharField(required=False)
    state = serializers.CharField(required=False)
    gstIn = serializers.CharField(required=False)
    other_address = serializers.JSONField(required=False)

    class Meta:
        model = MainUser
        fields = (
            'id', 'contact', 'contactName', 'email', 'is_verified', 'otp_created_at', 'otp_expiry', 'role', 'user_role',
            'business_type', 'business_category', 'business_description', 'is_documents_verified',
            'is_email_verified', 'is_businessOverview_verified', 'is_businessDetails_verified', 'is_allFields_verified',
            'business_pan', 'business_name', 'authorised_signatory_pan', 'pan_owner_name', 'billing_label', 'address',
            'pincode', 'landmark', 'city', 'state', 'operational_address', 'gstIn', 'other_address', 'current_step'
        )
