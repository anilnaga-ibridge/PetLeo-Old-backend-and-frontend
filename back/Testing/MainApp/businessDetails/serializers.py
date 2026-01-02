from rest_framework import serializers
from ..models import MainUser


class BusinessDetailsSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=False)
    contact = serializers.CharField(required=False)
    contactName = serializers.CharField(required=False)
    id = serializers.UUIDField(required=False)
    is_verified = serializers.BooleanField(required=False)
    otp_created_at = serializers.DateTimeField(required=False)
    otp_expiry = serializers.DateTimeField(required=False)
    role = serializers.CharField(default='admin')
    user_role = serializers.CharField(default='serviceProvider')
    current_step = serializers.CharField(required=False)
    # services = ServiceSerializer(many=True, read_only=True)
    business_type = serializers.CharField(required=False)
    business_category = serializers.CharField(required=False)
    business_description = serializers.CharField(required=False)
    is_email_verified = serializers.BooleanField(required=False)
    is_businessOverview_verified = serializers.BooleanField(required=False)
    is_businessDetails_verified = serializers.BooleanField(required=False)
    is_documents_verified = serializers.BooleanField(required=False)
    is_allFields_verified = serializers.BooleanField(required=False)
    business_pan = serializers.CharField(required=True)
    business_name = serializers.CharField(required=True)
    authorised_signatory_pan = serializers.CharField(required=True)
    pan_owner_name = serializers.CharField(required=True)
    billing_label = serializers.CharField(required=True)
    address = serializers.CharField(required=True)
    pincode = serializers.CharField(required=True)
    landmark = serializers.CharField(required=True)
    city = serializers.CharField(required=True)
    state = serializers.CharField(required=True)
    gstIn = serializers.CharField(required=True)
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

    def validate(self, data):
        operational_address = data.get('operational_address')
        other_address = data.get('other_address')

        if operational_address is False and not other_address:
            raise serializers.ValidationError(
                {"other_address": "Other address is required when operational address is False."})

        return data
