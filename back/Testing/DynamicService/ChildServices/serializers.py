from rest_framework import serializers
from DynamicService.models import ChildServices

class ChildServicesSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChildServices
        fields = ['id', 'name', 'value', 'viewOnly', 'viewGlobally', 'create', 'edit', 'delete']