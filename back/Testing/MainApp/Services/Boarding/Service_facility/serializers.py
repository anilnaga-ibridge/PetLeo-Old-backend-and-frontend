from rest_framework import serializers
from MainApp.models import BoardingServiceFacility


class AddServiceFacilitySerializer(serializers.ModelSerializer):
    class Meta:
        model = BoardingServiceFacility
        fields = ['id', 'name', 'description', 'status', 'createdBy']

    def create(self, validated_data):
        return BoardingServiceFacility.objects.create(**validated_data)

