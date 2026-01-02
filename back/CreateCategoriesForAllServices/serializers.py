import os

from rest_framework import serializers
from CreateCategoriesForAllServices.models import AllCategories
from ServiceProvider.models import MainUser
from StaticServices.models import Services
from django.conf import settings


class AllCategoriesSerializer(serializers.ModelSerializer):
    services = serializers.PrimaryKeyRelatedField(queryset=Services.objects.all())
    categoryName = serializers.CharField(required=True)
    user = serializers.PrimaryKeyRelatedField(
        queryset=MainUser.objects.all(),  # Ensure this is properly defined
        required=False
    )
    status = serializers.BooleanField(default=False)

    class Meta:
        model = AllCategories
        fields = '__all__'

    def validate_name(self, value):
        user = self.context['user']  # Get the user from the context
        if AllCategories.objects.filter(user=user, name=value).exists():
            raise serializers.ValidationError("A service facility with this name already exists for this user.")
        return value

    # def validate_categoryName(self, value):
    #     user = self.context['user']
    #     if AllCategories.objects.filter(user=user, categoryName=value).exclude(pk=id).exists():
    #         raise serializers.ValidationError("A category with this name already exists for this user.")
    #     return value

    def create(self, validated_data):
        user = self.context.get('user')
        validated_data['user'] = user

        instance = AllCategories.objects.create(**validated_data)

        category_image = validated_data.get('categoryImage', None)
        if category_image:
            media_folder = os.path.join(settings.MEDIA_ROOT, 'Category_Images')
            if not os.path.exists(media_folder):
                os.makedirs(media_folder)

            file_path = os.path.join(media_folder, category_image.name)
            with open(file_path, 'wb+') as destination:
                for chunk in category_image.chunks():
                    destination.write(chunk)

            file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
            instance.categoryImage = file_path
            instance.categoryImage_size = round(file_size_in_mbs, 2)
            instance.save()

        return instance

    def update(self, instance, validated_data):
        instance.categoryName = validated_data.get('categoryName', instance.categoryName)
        instance.serial_number = validated_data.get('serial_number', instance.serial_number)
        instance.status = validated_data.get('status', instance.status)
        instance.updatedAt = validated_data.get('updatedAt', instance.updatedAt)
        instance.createdAt = validated_data.get('createdAt', instance.createdAt)

        services = validated_data.get('services', None)
        if services:
            # Ensure to set the service instance properly
            instance.services = services

        category_image = validated_data.get('categoryImage', None)
        if category_image:
            if instance.categoryImage and os.path.exists(instance.categoryImage.path):
                os.remove(instance.categoryImage.path)

            media_folder = os.path.join(settings.MEDIA_ROOT, 'veterinary_category_image')
            if not os.path.exists(media_folder):
                os.makedirs(media_folder)

            file_path = os.path.join(media_folder, category_image.name)
            with open(file_path, 'wb+') as destination:
                for chunk in category_image.chunks():
                    destination.write(chunk)

            file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
            instance.categoryImage = file_path
            instance.categoryImage_size = round(file_size_in_mbs, 2)

        instance.save()
        return instance
