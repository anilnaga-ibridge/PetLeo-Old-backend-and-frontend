from rest_framework import serializers
# from Veterinary.veterinarian_list.serializers import VeterinarianListSerializer
from ServiceProvider.models import MainUser
from Settings.models import Commission
from Veterinary.models import Veterinarian, NewVetServiceList

class VeterinarianSignupSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = Veterinarian
        fields = [
            'id', 'fullName', 'email', 'contact', 'gender',
            'password', 'petCareCenter', 'aboutSelf', 'expert',
            'facebookLink', 'instagramLink', 'twitterLink', 'dribbleLink',
            'address', 'latitudes', 'longitudes', 'status', 'createdAt',
            'avatar', 'avatar_size', 'token', 'reset_password_token',
            'reset_password_expiry', 'is_password_created', 'role',
            'verificationStatus', 'blocked', 'is_individual', 'user_role',
            'commission', 'serviceFacility'
        ]
        extra_kwargs = {
            'password': {'write_only': True},
            'email': {'required': True},
            'fullName': {'required': True},
            'contact': {'required': True}
        }

    def create(self, validated_data):
        password = validated_data.pop('password')
        veterinarian = Veterinarian(**validated_data)
        veterinarian.set_password(password)
        veterinarian.is_password_created = True
        veterinarian.save()
        if 'serviceFacility' in self.initial_data:
            veterinarian.serviceFacility.set(self.initial_data.getlist('serviceFacility'))
        return veterinarian
