from rest_framework import serializers
from .models import Services, ChildServices

class ChildServicesSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChildServices
        fields = ['id', 'name', 'value', 'viewOnly', 'viewGlobally', 'create', 'edit', 'delete']

class ServicesSerializer(serializers.ModelSerializer):
    permissions = ChildServicesSerializer(many=True, required=False)

    class Meta:
        model = Services
        fields = ['id', 'name', 'display', 'permissions']

    def create(self, validated_data):
        permissions_data = validated_data.pop('permissions', [])
        service = Services.objects.create(**validated_data)
        for permission in permissions_data:
            ChildServices.objects.create(service=service, **permission)
        return service
