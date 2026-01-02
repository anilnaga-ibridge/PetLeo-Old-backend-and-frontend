import os
from rest_framework import serializers
from Grooming.models import GroomingSubCategoryList
from Grooming.models import Categories
from ServiceProvider.models import MainUser
from StaticServices.models import Services
from django.conf import settings


# class AllCategoriesSerializer(serializers.ModelSerializer):
#     services = serializers.PrimaryKeyRelatedField(queryset=Services.objects.all())
#     categoryName = serializers.CharField(required=True)
#
#     class Meta:
#         model = Categories
#         fields = '__all__'


class GroomingSubCategoryListSerializer(serializers.ModelSerializer):
    groomingCategory = serializers.PrimaryKeyRelatedField(queryset=Categories.objects.all())
    subCategoryImage_size = serializers.CharField(required=False, read_only=True)
    user = serializers.PrimaryKeyRelatedField(
        queryset=MainUser.objects.all(),  # Ensure this is properly defined
        required=False
    )

    class Meta:
        model = GroomingSubCategoryList
        fields = '__all__'

    def validate_name(self, value):
        user = self.context['user']  # Get the user from the context
        if GroomingSubCategoryList.objects.filter(user=user, name=value).exists():
            raise serializers.ValidationError("A service facility with this name already exists for this user.")
        return value

    def create(self, validated_data):
        user = self.context.get('user')
        validated_data['user'] = user
        instance = GroomingSubCategoryList.objects.create(**validated_data)

        category_image = validated_data.get('subCategoryImage', None)
        if category_image:
            media_folder = os.path.join(settings.MEDIA_ROOT, 'Grooming_SubCategory_Images')
            if not os.path.exists(media_folder):
                os.makedirs(media_folder)

            file_path = os.path.join(media_folder, category_image.name)
            with open(file_path, 'wb+') as destination:
                for chunk in category_image.chunks():
                    destination.write(chunk)

            file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
            relative_path = os.path.relpath(file_path, settings.MEDIA_ROOT)
            instance.subCategoryImage = relative_path
            instance.subCategoryImage_size = round(file_size_in_mbs, 2)
            instance.save()

        return instance

    def update(self, instance, validated_data):
        instance.subcategoryName = validated_data.get('subcategoryName', instance.subcategoryName)
        instance.status = validated_data.get('status', instance.status)
        instance.updatedAt = validated_data.get('updatedAt', instance.updatedAt)
        instance.createdAt = validated_data.get('createdAt', instance.createdAt)

        category_image = validated_data.get('subCategoryImage', None)
        if 'groomingCategory' in validated_data:
            instance.groomingCategory = validated_data['groomingCategory']

        if category_image:
            current_image_path = str(instance.subCategoryImage)
            if current_image_path and os.path.exists(os.path.join(settings.MEDIA_ROOT, current_image_path)):
                os.remove(os.path.join(settings.MEDIA_ROOT, current_image_path))

            media_folder = os.path.join(settings.MEDIA_ROOT, 'Grooming_SubCategory_Images')
            if not os.path.exists(media_folder):
                os.makedirs(media_folder)

            file_path = os.path.join(media_folder, category_image.name)
            with open(file_path, 'wb+') as destination:
                for chunk in category_image.chunks():
                    destination.write(chunk)

            file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
            relative_path = os.path.relpath(file_path, settings.MEDIA_ROOT)
            instance.subCategoryImage = relative_path
            instance.subCategoryImage_size = round(file_size_in_mbs, 2)

        instance.save()
        return instance
