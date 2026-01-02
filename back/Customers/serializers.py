import os

from django.contrib.auth.hashers import make_password
from django.utils import timezone
from rest_framework import serializers

from ServiceProvider.models import MainUser
from conf import settings
from Customers.models import Customer, Pet
from Customers.pets.serializers import PetSerializer
from ServiceProvider.serializers import MainUserSerializer

# class PetSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Pet
#         fields = '__all__'


class CustomerSerializer(serializers.Serializer):
    user = serializers.PrimaryKeyRelatedField(
        queryset=MainUser.objects.all(),  # Ensure this is properly defined
        required=False
    )
    pets = PetSerializer(many=True, source='pet_set', required=False)
    user_details = MainUserSerializer(many=True, source='mainUser_set', required=False)
    pet_count = serializers.SerializerMethodField()
    id = serializers.UUIDField(required=False)
    # serial_number = serializers.IntegerField(required=False)
    fullName = serializers.CharField(required=True)
    email = serializers.CharField(required=True)
    contact = serializers.CharField(required=True)
    password = serializers.CharField(write_only=True, required=False, allow_null=True, allow_blank=True)
    gender = serializers.CharField(required=False)
    address = serializers.CharField(required=False)
    token = serializers.CharField(required=False)
    status = serializers.BooleanField(required=False)
    role = serializers.CharField(default='customer')
    avatar = serializers.FileField(required=False, allow_null=True, allow_empty_file=True)
    avatar_size = serializers.DecimalField(required=False, max_digits=10, decimal_places=2)
    updatedAt = serializers.DateTimeField(default=timezone.now)

    class Meta:
        model = Customer
        fields = "__all__"

    def validate_name(self, value):
        user = self.context['user']  # Get the user from the context
        if Customer.objects.filter(user=user, name=value).exists():
            raise serializers.ValidationError("A service facility with this name already exists for this user.")
        return value

    def create(self, validated_data):
        user = self.context.get('user')
        validated_data['user'] = user

        avatar = validated_data.pop('avatar', None)

        if avatar:
            media_folder = os.path.join(settings.MEDIA_ROOT, 'Customer_avatar')
            if not os.path.exists(media_folder):
                os.makedirs(media_folder)

            file_path = os.path.join(media_folder, avatar.name)
            file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)

            validated_data['avatar'] = file_path
            validated_data['avatar_size'] = round(file_size_in_mbs, 2)

        customer = Customer.objects.create(**validated_data)
        return customer

    def update(self, instance, validated_data):
        instance.fullName = validated_data.get('fullName', instance.fullName)
        # instance.serial_number = validated_data.get('serial_number', instance.serial_number)
        instance.email = validated_data.get('email', instance.email)
        instance.contact = validated_data.get('contact', instance.contact)

        if 'password' in validated_data:
            instance.password = make_password(validated_data.get('password', instance.password))

        instance.gender = validated_data.get('gender', instance.gender)
        # instance.pets = validated_data.get('pets', instance.pets)
        instance.address = validated_data.get('address', instance.address)
        instance.status = validated_data.get('status', instance.status)
        instance.createdAt = validated_data.get('createdAt', instance.createdAt)
        instance.updatedAt = timezone.now()
        instance.avatar = validated_data.get('avatar', instance.avatar)

        avatar_image = validated_data.get('avatar', None)
        if avatar_image:
            if instance.avatar and os.path.exists(instance.avatar.path):
                os.remove(instance.avatar)

            media_folder = os.path.join(settings.MEDIA_ROOT, 'Customer_avatar')
            if not os.path.exists(media_folder):
                os.makedirs(media_folder)

            file_path = os.path.join(media_folder, avatar_image.name)
            with open(file_path, 'wb+') as destination:
                for chunk in avatar_image.chunks():
                    destination.write(chunk)

            file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
            instance.avatar = file_path
            instance.avatar_size = round(file_size_in_mbs, 2)

        instance.save()
        return instance

    def get_pet_count(self, obj):
        # Calculate the number of pets associated with the customer
        return obj.pet_set.count()  # This returns the length of t
