from rest_framework import serializers
from ServiceProvider.models import Subuser


class SubuserSerializer(serializers.ModelSerializer):
    avatar = serializers.FileField(required=False)

    class Meta:
        model = Subuser
        fields = ('id', 'fullname', 'email', 'contact', 'role', 'user_role', 'status', 'avatar')


class ListSubUsersSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subuser
        fields = '__all__'  # Or list the fields you want to include
