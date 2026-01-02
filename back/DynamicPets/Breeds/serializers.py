from rest_framework import serializers
from DynamicPets.models import PetType, PetBreed
from DynamicPets.serializers import PetTypeSerializer


class PetBreedSerializer(serializers.ModelSerializer):
    petType = PetTypeSerializer(read_only=True)

    class Meta:
        model = PetBreed
        fields = ['id', 'breed', 'petType', 'created_at']
    
    # def get_breeds(self, obj):
    #     return list(obj.petbreed_set.values_list('breed', flat=True))
    
    # def validate_breed(self, value):
    #     if not isinstance(value, list):
    #         raise serializers.ValidationError("Breed must be a list of breed names.")
    #     if not value:
    #         raise serializers.ValidationError("Breed list cannot be empty.")
    #     return value

    def create(self, validated_data):
        instance = PetBreed.objects.create(**validated_data)
        return instance

    def update(self, instance, validated_data):
        instance.breed = validated_data.get('breed', instance.breed)
        instance.petType = validated_data.get('petType', instance.petType)
        instance.save()
        return instance
    