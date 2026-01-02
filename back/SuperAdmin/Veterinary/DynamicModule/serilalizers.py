from rest_framework import serializers
from SuperAdmin.models import ModuleChoice
from SuperAdmin.Veterinary.DynamicProperty.serializers import DynamicPropertySerializer

class DynamicModuleSerializer(serializers.ModelSerializer):
    properties = DynamicPropertySerializer(many=True, read_only=True, source="dynamicproperty_set")
    class Meta:
        model = ModuleChoice
        fields = "__all__"

    def create(self, validated_data):
        instance = ModuleChoice.objects.create(**validated_data)
        return instance

    def update(self, instance, validated_data):
        instance.name = validated_data.get('name', instance.name)
        instance.value = validated_data.get('value', instance.value)
        instance.description = validated_data.get('description', instance.description)
        instance.status = validated_data.get('status', instance.status)
        instance.save()
        return instance
