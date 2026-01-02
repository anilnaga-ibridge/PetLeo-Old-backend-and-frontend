from rest_framework import serializers
from StaticServices.models import Services, ChildServices


class ServicesChoicesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Services
        fields = ['id', 'name', 'display']


class ChildServicesSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChildServices
        fields = [
            'name',
            'value',
            'viewOnly',
            'viewGlobally',
            'create',
            'edit',
            'delete',
        ]


# Serializer for Services
class ServicesSerializer(serializers.ModelSerializer):
    # Include the related ChildServices using the ChildServicesSerializer
    permissions = ChildServicesSerializer(many=True, read_only=True)
    service = serializers.CharField(source='display')
    display = serializers.CharField(required=False)
    name = serializers.CharField(required=False)
    id = serializers.AutoField(required=False)

    class Meta:
        model = Services
        fields = ['id', 'service', 'display', 'name', 'permissions']