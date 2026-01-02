import os

from django.contrib.auth.hashers import make_password
from rest_framework import serializers

from conf import settings
from ..models import CustomerModel, PetModel
from Customers.pets.serializers import PetSerializer


# class PetSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = PetModel
#         fields = '__all__'


class CustomerSerializer(serializers.Serializer):
    pets = PetSerializer(many=True, read_only=True, source='petmodel_set')
    # boarders = BoarderListSerializer(many=True, read_only=True, source='boarderlist_set')
    id = serializers.UUIDField(required=False)
    fullName = serializers.CharField(required=True)
    email = serializers.CharField(required=True)
    contact = serializers.CharField(required=True)
    password = serializers.CharField(write_only=True, required=False, allow_null=True, allow_blank=True)
    gender = serializers.CharField(required=False)
    # pets = serializers.JSONField(required=False)
    address = serializers.CharField(required=False)
    token = serializers.CharField(required=False)
    status = serializers.BooleanField(required=False)
    role = serializers.CharField(default='customer')
    avatar = serializers.FileField(required=False, allow_null=True, allow_empty_file=True)
    avatar_size = serializers.DecimalField(required=False, max_digits=10, decimal_places=2)

    class Meta:
        model = CustomerModel
        fields = ['id', 'role', 'fullName', 'email', 'contact', 'password', 'gender', 'avatar', 'avatar_size', 'address',
                  'status', 'pets', 'avatar', 'avatar_size']

    def create(self, validated_data):
        avatar = validated_data.pop('avatar', None)

        if avatar:
            media_folder = os.path.join(settings.MEDIA_ROOT, 'Customer_avatar')
            if not os.path.exists(media_folder):
                os.makedirs(media_folder)

            file_path = os.path.join(media_folder, avatar.name)
            file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)

            validated_data['avatar'] = file_path
            validated_data['avatar_size'] = round(file_size_in_mbs, 2)

        customer = CustomerModel.objects.create(**validated_data)
        return customer

    def update(self, instance, validated_data):
        instance.fullName = validated_data.get('fullName', instance.fullName)
        instance.email = validated_data.get('email', instance.email)
        instance.contact = validated_data.get('contact', instance.contact)

        if 'password' in validated_data:
            instance.password = make_password(validated_data.get('password', instance.password))

        instance.gender = validated_data.get('gender', instance.gender)
        # instance.pets = validated_data.get('pets', instance.pets)
        instance.address = validated_data.get('address', instance.address)
        instance.status = validated_data.get('status', instance.status)
        instance.createdAt = validated_data.get('createdAt', instance.createdAt)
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
