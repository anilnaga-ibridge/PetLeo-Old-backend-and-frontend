from rest_framework import serializers
from Services.models import ChildServices
from Services.serializers import ServicesSerializer

class ChildServicesSerializer(serializers.ModelSerializer):
    service = ServicesSerializer(read_only=True)
    class Meta:
        model = ChildServices
        fields = '__all__'