from rest_framework import serializers

# from RolesAndPermissions.serializers import RolesSerializer
from ServiceProvider.models import MainUser


class ListUsersSerializer(serializers.ModelSerializer):
    role_id = serializers.IntegerField(required=False, allow_null=True)
    class Meta:
        model = MainUser
        fields = '__all__'  # Or list the fields you want to include
