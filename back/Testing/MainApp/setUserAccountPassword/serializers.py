from django.contrib.auth.hashers import make_password
from django.core.files.storage import default_storage
from rest_framework import serializers
from ..models import MainUser


# class ServiceSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Service
#         fields = ['id', 'name', 'permission_codename']


class SetPasswordSerializer(serializers.Serializer):
    fullname = serializers.CharField(read_only=True)
    contact = serializers.CharField(read_only=True)
    email = serializers.EmailField(read_only=True)
    age = serializers.CharField(read_only=True)
    gender = serializers.CharField(read_only=True)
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
    organizationEmail = serializers.EmailField(max_length=100, required=False)
    locationUrl = serializers.URLField(max_length=100, required=False)
    business_registration_document = serializers.FileField(required=False)
    additional_or_training_certificates = serializers.FileField(required=False)
    address = serializers.JSONField(required=False)
    pincode = serializers.CharField(required=False)
    city = serializers.CharField(required=False)
    state = serializers.CharField(required=False)
    landmark = serializers.CharField(required=False)
    password = serializers.CharField(write_only=True)
    # services = ServiceSerializer(many=True, required=False)

    class Meta:
        model = MainUser
        fields = (
            'id', 'fullname', 'email', 'contact', 'role', 'user_role', 'token', 'is_verified', 'is_media_verified',
            'is_organization_verified', 'otp_created_at', 'otp_expiry', 'id_card_front', 'id_card_back',
            'organization_name', 'business_registration_document', 'address', 'pincode', 'city',
            'state', 'landmark', 'password'
        )

    def update(self, instance, validated_data):
        # Here we update the password, ensure it is hashed
        instance.id = validated_data.get('id', instance.id)
        instance.token = validated_data.get('token', instance.token)
        instance.fullname = validated_data.get('fullname', instance.fullname)
        instance.email = validated_data.get('email', instance.email)
        instance.contact = validated_data.get('contact', instance.contact)
        instance.role = validated_data.get('role', instance.role)
        instance.user_role = validated_data.get('role', instance.user_role)
        instance.id_card_front = validated_data.get('id_card_front', instance.id_card_front)
        instance.id_card_back = validated_data.get('id_card_back', instance.id_card_back)
        instance.password = make_password(validated_data.get('password', instance.password))
        instance.organization_name = validated_data.get('organization_name', instance.organization_name)
        instance.organizationEmail = validated_data.get('organizationEmail', instance.organizationEmail)
        # instance.organization_type = validated_data.get('organization_type', instance.organization_type)
        instance.business_registration_document = validated_data.get('business_registration_document', instance.business_registration_document)
        instance.additional_or_training_certificates = validated_data.get('additional_or_training_certificates', instance.additional_or_training_certificates)
        instance.veterinary_license_info = validated_data.get('veterinary_license_info', instance.veterinary_license_info)
        instance.address = validated_data.get('address', instance.address)
        instance.pincode = validated_data.get('pincode', instance.pincode)
        instance.city = validated_data.get('city', instance.city)
        instance.state = validated_data.get('state', instance.state)
        instance.landmark = validated_data.get('landmark', instance.landmark)
        instance.locationUrl = validated_data.get('locationUrl', instance.locationUrl)
        instance.current_step = validated_data.get('current_step', instance.current_step)

        # Update password if provided
        # password = validated_data.get('password')
        # if password:
        #     instance.password = make_password(password)

        # Update services
        # if 'services' in validated_data:
        #     services_data = validated_data.pop('services')
        #     instance.services.clear()
            # for service_data in services_data:
                # service = Service.objects.get(id=service_data['id'])
                # instance.services.add(service)
        instance.save()
        return instance

    def get_file_path(self, file_field):
        """Helper method to get the file path if the file exists."""
        if file_field and default_storage.exists(file_field.name):
            return file_field.url
        return None
