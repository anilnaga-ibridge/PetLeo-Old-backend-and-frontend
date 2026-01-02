"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(CustomerModel, on_delete=models.CASCADE)
    petName = models.CharField(max_length=55, null=True, blank=True)
    petType = models.CharField(max_length=55, null=True, blank=True)
    breed = models.CharField(max_length=55, null=True, blank=True)
    dateOfBirth = models.CharField(max_length=55, null=True, blank=True)
    age = models.IntegerField(null=True, blank=True)
    gender = models.CharField(max_length=55, null=True, blank=True)
    weight = models.DecimalField(max_digits=10, decimal_places=2)
    weightUnit = models.CharField(max_length=255, null=True, blank=True)
    height = models.DecimalField(max_digits=10, decimal_places=2)
    heightUnit = models.CharField(max_length=255, null=True, blank=True)
    additionalInfo = models.CharField(max_length=255, null=True, blank=True)
    status = models.BooleanField(default=False)
    avatar = models.ImageField(upload_to='pet_avatar/', null=True, blank=True)
    avatar_size = models.CharField(max_length=100, blank=True, null=True)
    createdAt = models.DateTimeField(default=timezone.now)
"""


import os

from rest_framework import serializers

from ServiceProvider.models import MainUser
from conf import settings
from Customers.models import Pet, Customer
# from Customers.serializers import CustomerSerializer
from DynamicPets.models import PetBreed, PetType
from DynamicPets.serializers import PetTypeSerializer
from DynamicPets.Breeds.serializers import PetBreedSerializer


class PetSerializer(serializers.Serializer):
    id = serializers.UUIDField(required=False)
    user = serializers.PrimaryKeyRelatedField(
        queryset=MainUser.objects.all(),  # Ensure this is properly defined
        required=False
    )
    owner = serializers.PrimaryKeyRelatedField(queryset=Customer.objects.all())
    # owner_details = CustomerSerializer(many=True, source='owner_set', required=False)
    petName = serializers.CharField(required=True)
     # Show related info
    petType = serializers.PrimaryKeyRelatedField(queryset=PetType.objects.all(), write_only=True)
    breed = serializers.PrimaryKeyRelatedField(queryset=PetBreed.objects.all(), write_only=True)
    # petType_details = PetTypeSerializer(source='petType', read_only=True)
    breed_details = PetBreedSerializer(source='breed', read_only=True)
    dateOfBirth = serializers.CharField(required=True)
    age = serializers.CharField(required=True)
    gender = serializers.CharField(required=True)
    weight = serializers.DecimalField(required=True, max_digits=10, decimal_places=2)
    weightUnit = serializers.CharField(required=True)
    height = serializers.DecimalField(required=True, max_digits=10, decimal_places=2)
    heightUnit = serializers.CharField(required=True)
    additionalInfo = serializers.CharField(required=False,allow_null=True, allow_blank=True)
    status = serializers.BooleanField(required=False)
    avatar = serializers.ImageField(required=False)
    avatar_size = serializers.CharField(required=False)
    createdAt = serializers.DateTimeField(required=False)

    class Meta:
        model = Pet
        fields = "__all__"

    def validate_name(self, value):
        user = self.context['user']  # Get the user from the context
        if Pet.objects.filter(user=user, name=value).exists():
            raise serializers.ValidationError("A service facility with this name already exists for this user.")
        return value

    def create(self, validated_data):
        user = self.context.get('user')
        validated_data['user'] = user
        avatar = validated_data.pop('avatar', None)
        owner = validated_data.pop('owner', None)

        if avatar:
            media_folder = os.path.join(settings.MEDIA_ROOT, 'Pet_avatar')
            if not os.path.exists(media_folder):
                os.makedirs(media_folder)

            # Create the full path for the file
            file_path = os.path.join(media_folder, avatar.name)

            # Calculate the file size in MBs
            file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)

            # Save the file path size in the model
            validated_data['avatar'] = file_path
            validated_data['avatar_size'] = round(file_size_in_mbs, 2)

        pet = Pet.objects.create(owner=owner, **validated_data)
        return pet

    def update(self, instance, validated_data):
        instance.petName = validated_data.get('petName', instance.petName)
        instance.serial_number = validated_data.get('serial_number', instance.serial_number)
        instance.petType = validated_data.get('petType', instance.petType)
        instance.breed = validated_data.get('breed', instance.breed)
        instance.dateOfBirth = validated_data.get('dateOfBirth', instance.dateOfBirth)
        instance.age = validated_data.get('age', instance.age)
        instance.weight = validated_data.get('weight', instance.weight)
        instance.weightUnit = validated_data.get('weightUnit', instance.weightUnit)
        instance.height = validated_data.get('height', instance.height)
        instance.heightUnit = validated_data.get('heightUnit', instance.heightUnit)
        instance.additionalInfo = validated_data.get('additionalInfo', instance.additionalInfo)
        instance.status = validated_data.get('status', instance.status)
        instance.createdAt = validated_data.get('createdAt', instance.createdAt)
        avatar_image = validated_data.get('avatar', None)
        if avatar_image:
            if instance.avatar and os.path.exists(instance.avatar.path):
                os.remove(instance.avatar.path)

            media_folder = os.path.join(settings.MEDIA_ROOT, 'Pet_avatar')
            if not os.path.exists(media_folder):
                os.remove(media_folder)

            file_path = os.path.join(media_folder, avatar_image.name)
            with open(file_path, 'wb+') as destination:
                for chunk in avatar_image.chunks():
                    destination.write(chunk)

            file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
            instance.avatar = file_path
            instance.avatar_size = round(file_size_in_mbs, 2)
        instance.save()
        return instance


# class PetSerializer(serializers.ModelSerializer):
#     owner = CustomerSerializer()
#     petType = serializers.PrimaryKeyRelatedField(queryset=PetType.objects.all())
#     breed = serializers.PrimaryKeyRelatedField(queryset=PetBreed.objects.all())
#     avatar = serializers.ImageField(required=False, allow_null=True)

#     class Meta:
#         model = Pet
#         fields = '__all__'

#     def validate_petName(self, value):
#         user = self.context.get('user')
#         if user and Pet.objects.filter(user=user, petName=value).exists():
#             raise serializers.ValidationError("A pet with this name already exists for this user.")
#         return value

#     def create(self, validated_data):
#         user = self.context.get('user')
#         avatar = validated_data.pop('avatar', None)

#         validated_data['user'] = user

#         pet = Pet.objects.create(**validated_data)

#         if avatar:
#             pet.avatar = avatar
#             pet.avatar_size = round(pet.avatar.size / (1024 * 1024), 2)
#             pet.save()

#         return pet

#     def update(self, instance, validated_data):
#         for attr, value in validated_data.items():
#             setattr(instance, attr, value)

#         if 'avatar' in validated_data:
#             avatar = validated_data['avatar']
#             if avatar:
#                 if instance.avatar and instance.avatar.path and os.path.exists(instance.avatar.path):
#                     os.remove(instance.avatar.path)
#                 instance.avatar_size = round(avatar.size / (1024 * 1024), 2)

#         instance.save()
#         return instance
