from django.contrib.auth.hashers import check_password
from django.core.files.storage import default_storage
from rest_framework import serializers
from ServiceProvider.models import Subuser


class SubuserLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        email = data.get('email')
        password = data.get('password')

        if not password:
            raise serializers.ValidationError("Password field is empty. Please set a password for your account.")

        # Check if the user exists
        try:
            subuser = Subuser.objects.get(email=email)
        except Subuser.DoesNotExist:
            raise serializers.ValidationError("Subuser with this email does not exist.")

        # Check if the password is correct
        if not check_password(password, subuser.password):
            raise serializers.ValidationError("Incorrect password.")

        # Attach additional user data to the validated data
        data['subuser'] = subuser
        data['fullname'] = subuser.fullname
        data['email'] = subuser.email
        data['id'] = subuser.id
        data['role'] = subuser.role
        data['user_role'] = subuser.user_role
        data['contact'] = subuser.contact
        data['is_subuser_created_password'] = subuser.is_subuser_created_password
        data['avatar'] = self.get_file_path(subuser.avatar)

        return data

    def get_file_path(self, file_field):
        """Helper method to get the file path if the file exists."""
        if file_field and default_storage.exists(file_field.name):
            return file_field.url
        return None
