from rest_framework import serializers
from StaticServices.models import Services, ChildServices


class ServicesChoicesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Services
        fields = ['id', 'name', 'display']
        

class ChildServicesSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChildServices
        fields = ['name', 'value', 'viewOnly', 'viewGlobally', 'create', 'edit', 'delete']


class ServicesSerializer(serializers.ModelSerializer):
    permissions = ChildServicesSerializer(many=True, read_only=True)
    service = serializers.CharField(source='display', read_only=True)
    display = serializers.CharField(required=False)
    name = serializers.CharField(required=False)


    class Meta:
        model = Services
        fields = ['id', 'service', 'permissions', 'display', 'name']