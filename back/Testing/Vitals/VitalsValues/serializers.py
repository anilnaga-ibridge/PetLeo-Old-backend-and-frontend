from rest_framework import serializers
from Customers.models import Pet
from SuperAdmin.models import VitalsProperty, PetVitalValue


class PetVitalValueItemSerializer(serializers.Serializer):
    property = serializers.PrimaryKeyRelatedField(queryset=VitalsProperty.objects.all())
    value = serializers.CharField()


class BulkPetVitalValueSerializer(serializers.Serializer):
    pet = serializers.PrimaryKeyRelatedField(queryset=Pet.objects.all())
    values = PetVitalValueItemSerializer(many=True)

    class Meta:
        fields = ['pet', 'values']
    

# Serializer for VitalsProperty
class VitalsPropertySerializer(serializers.ModelSerializer):
    class Meta:
        model = VitalsProperty
        fields = '__all__'


# Serializer for PetVitalValue
class PetVitalValueSerializer(serializers.ModelSerializer):
    class Meta:
        model = PetVitalValue
        fields = '__all__'

