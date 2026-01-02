from rest_framework import serializers
from Boarding.models import ServiceFacility
from ServiceProvider.models import MainUser


class MainUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = MainUser
        fields = ['id', 'fullName', 'email', 'contact', 'services']


class ServiceFacilitySerializer(serializers.ModelSerializer):
    user = serializers.SerializerMethodField()

    class Meta:
        model = ServiceFacility
        fields = ['id', 'name', 'description', 'status', 'createdBy', 'user']

    def get_user(self, obj):
        user = self.context.get('user')
        if user:
            return MainUserSerializer(user).data
        return None

    def validate_name(self, value):
        user = self.context['user']  # Get the user from the context
        if ServiceFacility.objects.filter(user=user, name=value).exists():
            raise serializers.ValidationError("A service facility with this name already exists for this user.")
        return value

    def create(self, validated_data):
        # Ensure the user is properly assigned from the context
        validated_data['user'] = self.context['user']
        return super().create(validated_data)  # Use the parent class's create method
