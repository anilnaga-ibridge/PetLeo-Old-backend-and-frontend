from rest_framework import serializers
from ..models import MainUser


class DocumentVerificationSerializer(serializers.Serializer):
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
    aadharCardNumber = serializers.CharField(required=True)
    business_registration_proof = serializers.FileField(required=True)
    business_registration_proof_size = serializers.CharField(required=False)
    company_pan_file = serializers.FileField(required=True)
    company_pan_file_size = serializers.CharField(required=False)
    status = serializers.CharField(required=False)
    plan = serializers.CharField(required=False)

    class Meta:
        model = MainUser
        fields = (
            'id', 'is_verified', 'role', 'contact', 'contactName', 'email', 'role', 'user_role',
            'business_type', 'business_category', 'business_description', 'is_email_verified', 'is_documents_verified',
            'is_businessOverview_verified', 'is_businessDetails_verified', 'is_allFields_verified', 'otp_created_at',
            'otp_expiry', 'business_pan', 'business_name', 'authorised_signatory_pan', 'pan_owner_name', 'billing_label',
            'address', 'pincode', 'landmark', 'city', 'state', 'operational_address', 'gstIn', 'other_address',
            'current_step' 'aadharCardNumber', 'business_registration_proof', 'company_pan_file',
            'business_registration_proof_size', 'company_pan_file_size', 'is_allFields_verified', 'status', 'plan'
        )

        # def validate_business_registration_proof(self, value):
        #     return self.validate_file(value, ['img/jpeg', 'img/png', 'application/pdf'], 4, 2)
        #
        # def validate_company_pan_file(self, value):
        #     return self.validate_file(value, ['img/jpeg', 'img/png', 'application/pdf'], 4, 2)
        #
        # def validate_file(self, file, allowed_types, img_size_limit, pdf_size_limit):
        #     ext = os.path.splitext(file.name)[1].lower()
        #     if file.content_type not in allowed_types:
        #         raise serializers.ValidationError(f'File type {file.content_type} is not supported.')
        #
        #     size_mb = file.size / (1024 * 1024)
        #     if file.content_type in ['img/jpeg', 'img/png'] and size_mb > img_size_limit:
        #         raise serializers.ValidationError(f'Image size should not exceed {img_size_limit} MB.')
        #     if file.content_type == 'application/pdf' and size_mb > pdf_size_limit:
        #         raise serializers.ValidationError(f'PDF size should not exceed {pdf_size_limit} MB.')
        #
        #     file_size_mb = round(size_mb, 2)
        #     if 'business_registration_proof' in self.initial_data and file == self.initial_data['business_registration_proof']:
        #         self.initial_data['business_registration_proof_size'] = file_size_mb
        #     if 'company_pan_file' in self.initial_data and file == self.initial_data['company_pan_file']:
        #         self.initial_data['company_pan_file_size'] = file_size_mb
        #
        #     return file
        #
        # def create(self, validated_data):
        #     validated_data['business_registration_proof_size'] = round(validated_data['business_registration_proof'].size / (1024 * 1024), 2)
        #     validated_data['company_pan_file_size'] = round(validated_data['company_pan_file_size'].size / (1024 * 1024), 2)
        #     return super().create(validated_data)
