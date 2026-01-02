from rest_framework import serializers
from ServiceProvider.models import MainUser


class MainUserSerializer(serializers.Serializer):
    email = serializers.EmailField(required=False)
    contact = serializers.CharField(required=False)
    fullName = serializers.CharField(required=False)
    id = serializers.UUIDField(required=False)
    is_verified = serializers.BooleanField(required=False)
    otp_created_at = serializers.DateTimeField(required=False)
    otp_expiry = serializers.DateTimeField(required=False)
    # role = serializers.CharField(default='admin')
    user_role = serializers.CharField(required=False)
    # services = ServiceSerializer(many=True, read_only=True)
    business_type = serializers.CharField(required=False)
    business_category = serializers.CharField(required=False)
    business_description = serializers.CharField(required=False)
    is_email_verified = serializers.BooleanField(required=False)
    is_businessOverview_verified = serializers.BooleanField(required=False)
    is_businessDetails_verified = serializers.BooleanField(required=False)
    is_documents_verified = serializers.BooleanField(required=False)
    is_allFields_verified = serializers.BooleanField(required=False)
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
    aadharCardNumber = serializers.CharField(required=False)
    business_registration_proof = serializers.FileField(required=False)
    business_registration_proof_size = serializers.CharField(required=False)
    company_pan_file = serializers.FileField(required=False)
    company_pan_file_size = serializers.CharField(required=False)
    status = serializers.CharField(required=False)
    plan = serializers.CharField(required=False)

    class Meta:
        model = MainUser
        fields = (
            'id', 'is_verified', 'role', 'contact', 'fullName', 'email', 'role', 'user_role',
            'business_type', 'business_category', 'business_description', 'is_email_verified', 'is_documents_verified',
            'is_businessOverview_verified', 'is_businessDetails_verified', 'is_allFields_verified', 'otp_created_at',
            'otp_expiry', 'business_pan', 'business_name', 'authorised_signatory_pan', 'pan_owner_name', 'billing_label',
            'address', 'pincode', 'landmark', 'city', 'state', 'operational_address', 'gstIn', 'other_address',
            'current_step' 'aadharCardNumber', 'business_registration_proof', 'company_pan_file',
            'business_registration_proof_size', 'company_pan_file_size', 'is_allFields_verified', 'status', 'plan'
        )
    
        def validate(self, data):
            operational_address = data.get('operational_address')
            other_address = data.get('other_address')

            if operational_address is False and not other_address:
                raise serializers.ValidationError(
                    {"other_address": "Other address is required when operational address is False."})

            return data