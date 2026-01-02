from django.core.files.storage import default_storage
from rest_framework import serializers
from ServiceProvider.models import MainUser
from StaticServices.models import Services


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        email = data.get('email')
        password = data.get('password')

        if not password:
            raise serializers.ValidationError("Password field is empty. Please set a password for your account.")

        # Check if the user exists
        try:
            service_provider = MainUser.objects.get(email=email)
        except MainUser.DoesNotExist:
            raise serializers.ValidationError("Service provider with this email does not exist.")

        # Check if the password is correct
        if not service_provider.check_password(password):
            raise serializers.ValidationError("Incorrect password.")

        data['service_provider'] = service_provider
        data['fullname'] = service_provider.fullname
        data['email'] = service_provider.email
        data['id'] = service_provider.id
        data['role'] = service_provider.role
        data['user_role'] = service_provider.user_role
        data['contact'] = service_provider.contact
        data['is_verified'] = service_provider.is_verified
        # data['token'] = service_provider.token
        data['services'] = ServiceSerializer(service_provider.services.all(), many=True).data
        data['address'] = service_provider.address
        data['pincode'] = service_provider.pincode
        data['landmark'] = service_provider.landmark
        data['city'] = service_provider.city
        data['state'] = service_provider.state
        data['current_step'] = service_provider.current_step
        data['form_data'] = service_provider.form_data

        data['id_card_front'] = self.get_file_path(service_provider.id_card_front)
        data['id_card_back'] = self.get_file_path(service_provider.id_card_back)
        data['business_registration_document'] = self.get_file_path(service_provider.business_registration_document)
        return data

    def get_file_path(self, file_field):
        """Helper method to get the file path if the file exists."""
        if file_field and default_storage.exists(file_field.name):
            return file_field.url
        return None


class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Services
        fields = ['id', 'name', 'permission_codename']  # Adjust fields as per your Service model

