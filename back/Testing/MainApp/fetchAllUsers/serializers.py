from rest_framework import serializers
from ..models import MainUser


class ListUsersSerializer(serializers.ModelSerializer):
    class Meta:
        model = MainUser
        fields = '__all__'  # Or list the fields you want to include
