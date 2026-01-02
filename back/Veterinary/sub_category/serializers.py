import os
from rest_framework import serializers

from ServiceProvider.models import MainUser
from Veterinary.models import VetSubCategoryList
from CreateCategoriesForAllServices.models import AllCategories
from StaticServices.models import Services
from django.conf import settings


class AllCategoriesSerializer(serializers.ModelSerializer):
    services = serializers.PrimaryKeyRelatedField(queryset=Services.objects.all())
    categoryName = serializers.CharField(required=True)

    class Meta:
        model = AllCategories
        fields = '__all__'

    # def create(self, validated_data):
    #     # category_choices_data = validated_data.pop('categoryChoices', [])
    #
    #     instance = AllCategories.objects.create(**validated_data)
    #
    #     # if category_choices_data:
    #     #     instance.categoryChoices.set(category_choices_data)
    #
    #     category_image = validated_data.get('categoryImage', None)
    #     if category_image:
    #         media_folder = os.path.join(settings.MEDIA_ROOT, 'veterinary_category_image')
    #         if not os.path.exists(media_folder):
    #             os.makedirs(media_folder)
    #
    #         file_path = os.path.join(media_folder, category_image.name)
    #         with open(file_path, 'wb+') as destination:
    #             for chunk in category_image.chunks():
    #                 destination.write(chunk)
    #
    #         file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
    #         instance.categoryImage = file_path
    #         instance.categoryImage_size = round(file_size_in_mbs, 2)
    #         instance.save()
    #
    #     return instance
    #
    # def update(self, instance, validated_data):
    #     # category_choices_data = validated_data.pop('categoryChoices', [])
    #
    #     instance.categoryName = validated_data.get('categoryName', instance.categoryName)
    #     instance.status = validated_data.get('status', instance.status)
    #     instance.updatedAt = validated_data.get('updatedAt', instance.updatedAt)
    #     instance.createdAt = validated_data.get('createdAt', instance.createdAt)
    #
    #     # if category_choices_data:
    #     #     instance.categoryChoices.set(category_choices_data)
    #
    #     category_image = validated_data.get('categoryImage', None)
    #     if category_image:
    #         if instance.categoryImage and os.path.exists(instance.categoryImage.path):
    #             os.remove(instance.categoryImage.path)
    #
    #         media_folder = os.path.join(settings.MEDIA_ROOT, 'veterinary_category_image')
    #         if not os.path.exists(media_folder):
    #             os.makedirs(media_folder)
    #
    #         file_path = os.path.join(media_folder, category_image.name)
    #         with open(file_path, 'wb+') as destination:
    #             for chunk in category_image.chunks():
    #                 destination.write(chunk)
    #
    #         file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
    #         instance.categoryImage = file_path
    #         instance.categoryImage_size = round(file_size_in_mbs, 2)
    #
    #     instance.save()
    #     return instance


class VetSubCategoryListSerializer(serializers.ModelSerializer):
    subcategoryName = serializers.CharField(required=True)
    category = serializers.PrimaryKeyRelatedField(queryset=AllCategories.objects.all())
    user = serializers.PrimaryKeyRelatedField(
        queryset=MainUser.objects.all(),  # Ensure this is properly defined
        required=False
    )
    class Meta:
        model = VetSubCategoryList
        fields = '__all__'

    def validate_name(self, value):
        user = self.context['user']  # Get the user from the context
        if VetSubCategoryList.objects.filter(user=user, name=value).exists():
            raise serializers.ValidationError("A service facility with this name already exists for this user.")
        return value

    def create(self, validated_data):
        user = self.context.get('user')
        validated_data['user'] = user
        subCategory_image = validated_data.pop('subCategoryImage', None)
        instance = VetSubCategoryList.objects.create(**validated_data)

        if subCategory_image:
            media_folder = os.path.join(settings.MEDIA_ROOT, 'Veterinary_SubCategory_Images')
            if not os.path.exists(media_folder):
                os.makedirs(media_folder)

            file_path = os.path.join(media_folder, subCategory_image.name)
            with open(file_path, 'wb+') as destination:
                for chunk in subCategory_image.chunks():
                    destination.write(chunk)

            file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
            relative_path = os.path.relpath(file_path, settings.MEDIA_ROOT)
            instance.subCategoryImage = relative_path
            instance.subCategoryImage_size = round(file_size_in_mbs, 2)
            instance.save()

        return instance

    def update(self, instance, validated_data):
        # Handle subCategoryImage if provided
        subCategory_image = validated_data.pop('subCategoryImage', None)

        # Update fields using validated data, retaining existing values if not provided
        instance.subcategoryName = validated_data.get('subcategoryName', instance.subcategoryName)

        # Properly update the category if it is provided in the validated data
        if 'category' in validated_data:
            # Ensure the `category` field is correctly set using the provided value
            instance.category = validated_data['category']

        # Update other fields if present
        instance.status = validated_data.get('status', instance.status)
        instance.serial_number = validated_data.get('serial_number', instance.serial_number)
        instance.updatedAt = validated_data.get('updatedAt', instance.updatedAt)
        instance.createdAt = validated_data.get('createdAt', instance.createdAt)

        # Handling subCategoryImage updates
        if subCategory_image:
            # Remove existing image file if it exists
            if instance.subCategoryImage and os.path.exists(
                    os.path.join(settings.MEDIA_ROOT, instance.subCategoryImage)):
                os.remove(os.path.join(settings.MEDIA_ROOT, instance.subCategoryImage))

            # Create the media folder if it does not exist
            media_folder = os.path.join(settings.MEDIA_ROOT, 'Veterinary_SubCategory_Images')
            if not os.path.exists(media_folder):
                os.makedirs(media_folder)

            # Save the new image
            file_path = os.path.join(media_folder, subCategory_image.name)
            with open(file_path, 'wb+') as destination:
                for chunk in subCategory_image.chunks():
                    destination.write(chunk)

            # Calculate and save the image size
            file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
            relative_path = os.path.relpath(file_path, settings.MEDIA_ROOT)
            instance.subCategoryImage = relative_path
            instance.subCategoryImage_size = round(file_size_in_mbs, 2)

        # Save the updated instance
        instance.save()
        return instance

