import os

from rest_framework import serializers
from MainApp.models import AllCategories, Services
from django.conf import settings


class AllCategoriesSerializer(serializers.ModelSerializer):
    services = serializers.PrimaryKeyRelatedField(queryset=Services.objects.all())
    categoryName = serializers.CharField(required=True)

    class Meta:
        model = AllCategories
        fields = '__all__'

    def create(self, validated_data):
        # category_choices_data = validated_data.pop('categoryChoices', [])

        instance = AllCategories.objects.create(**validated_data)

        # if category_choices_data:
        #     instance.categoryChoices.set(category_choices_data)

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
        # category_choices_data = validated_data.pop('categoryChoices', [])

        instance.categoryName = validated_data.get('categoryName', instance.categoryName)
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