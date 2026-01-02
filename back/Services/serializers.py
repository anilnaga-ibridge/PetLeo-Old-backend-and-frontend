from rest_framework import serializers
from .models import Services, ChildServices

class ChildServicesSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChildServices
        fields = ['id', 'name', 'value', 'viewOnly', 'viewGlobally', 'can_create', 'can_edit', 'can_delete']

class ServicesSerializer(serializers.ModelSerializer):
    permissions = ChildServicesSerializer(many=True, required=False)

    class Meta:
        model = Services
        fields = '__all__'

    def create(self, validated_data):
        permissions_data = validated_data.pop('permissions', [])
        service = Services.objects.create(**validated_data)
        for permission in permissions_data:
            ChildServices.objects.create(service=service, **permission)
        return service
