from rest_framework import serializers
from .models import PetType


class PetTypeSerializer(serializers.Serializer):
    id = serializers.CharField(required=False)
    name = serializers.CharField(required=True)
    key = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    breeds = serializers.SerializerMethodField()
    
    class Meta:
        model = PetType
        fields = ['id', 'name', 'key', 'created_at']
        read_only_fields = ['id', 'key', 'created_at']
    
    def get_breeds(self, obj):
        # Return list of dicts with both ID and name
        return list(obj.breeds.values('id', 'breed'))

        
    def create(self, validated_data):
        instance = PetType.objects.create(**validated_data)
        return instance

    def update(self, instance, validated_data):
        instance.name = validated_data.get('name', instance.name)
        instance.key = validated_data.get('key', instance.key)
        instance.save()
        return instance