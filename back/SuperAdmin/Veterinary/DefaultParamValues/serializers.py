from rest_framework import serializers
from SuperAdmin.models import DynamicPropertyValue


class DynamicPropertyValueSerializer(serializers.ModelSerializer):
    property_name = serializers.CharField(source="property.name", read_only=True)
    property_key = serializers.CharField(source="property.key", read_only=True)
    module = serializers.CharField(source="property.module.name", read_only=True)

    class Meta:
        model = DynamicPropertyValue
        fields = '__all__'
    
    def create(self, validated_data):
        instance = DynamicPropertyValue.objects.create(**validated_data)
        return instance
    
    def update(self, instance, validated_data):
        instance.value = validated_data.get('value', instance.value)
        instance.save()
        return instance