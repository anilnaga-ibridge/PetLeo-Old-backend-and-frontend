import os
from rest_framework import serializers
from MainApp.models import GroomingSubCategoryList, AllCategories, Services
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


class GroomingSubCategoryListSerializer(serializers.ModelSerializer):
    groomingCategory = serializers.PrimaryKeyRelatedField(queryset=AllCategories.objects.all())
    subCategoryImage_size = serializers.CharField(required=False, read_only=True)

    class Meta:
        model = GroomingSubCategoryList
        fields = '__all__'

    def create(self, validated_data):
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



# class GroomingCategoryListSerializer(serializers.ModelSerializer):
#     categoryChoiceId = serializers.PrimaryKeyRelatedField(queryset=GroomingCategoryChoice.objects.all())
#     categoryImage_size = serializers.CharField(required=False, read_only=True)
#     categoryChoices = serializers.PrimaryKeyRelatedField(
#         many=True,
#         queryset=GroomingCategoryChoice.objects.all(),
#         required=False
#     )
#
#     class Meta:
#         model = GroomingCategoryList
#         fields = '__all__'
#
#     def create(self, validated_data):
#         category_choices_data = validated_data.pop('categoryChoices', [])
#
#         instance = GroomingCategoryList.objects.create(**validated_data)
#
#         if category_choices_data:
#             instance.categoryChoices.set(category_choices_data)
#
#         category_image = validated_data.get('categoryImage', None)
#         if category_image:
#             media_folder = os.path.join(settings.MEDIA_ROOT, 'veterinary_category_image')
#             if not os.path.exists(media_folder):
#                 os.makedirs(media_folder)
#
#             file_path = os.path.join(media_folder, category_image.name)
#             with open(file_path, 'wb+') as destination:
#                 for chunk in category_image.chunks():
#                     destination.write(chunk)
#
#             file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
#             instance.categoryImage = file_path
#             instance.categoryImage_size = round(file_size_in_mbs, 2)
#             instance.save()
#
#         return instance
#
#     def update(self, instance, validated_data):
#         category_choices_data = validated_data.pop('categoryChoices', [])
#
#         instance.subCategory = validated_data.get('subCategory', instance.subCategory)
#         instance.status = validated_data.get('status', instance.status)
#         instance.updatedAt = validated_data.get('updatedAt', instance.updatedAt)
#         instance.createdAt = validated_data.get('createdAt', instance.createdAt)
#
#         if category_choices_data:
#             instance.categoryChoices.set(category_choices_data)
#
#         category_image = validated_data.get('categoryImage', None)
#         if category_image:
#             if instance.categoryImage and os.path.exists(instance.categoryImage.path):
#                 os.remove(instance.categoryImage.path)
#
#             media_folder = os.path.join(settings.MEDIA_ROOT, 'veterinary_category_image')
#             if not os.path.exists(media_folder):
#                 os.makedirs(media_folder)
#
#             file_path = os.path.join(media_folder, category_image.name)
#             with open(file_path, 'wb+') as destination:
#                 for chunk in category_image.chunks():
#                     destination.write(chunk)
#
#             file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
#             instance.categoryImage = file_path
#             instance.categoryImage_size = round(file_size_in_mbs, 2)
#
#         instance.save()
#         return instance

# class GroomingCategoryListSerializer(serializers.ModelSerializer):
#     categoryChoiceId = serializers.PrimaryKeyRelatedField(queryset=GroomingCategoryChoice.objects.all())
#     categoryImage_size = serializers.CharField(required=False, read_only=True)
#     categoryChoices = serializers.PrimaryKeyRelatedField(
#         many=True,
#         queryset=GroomingCategoryChoice.objects.all(),
#         required=False
#     )
#
#     class Meta:
#         model = GroomingCategoryList
#         fields = '__all__'
#
#     def create(self, validated_data):
#         # Extract categoryChoices from validated_data
#         category_choices_data = validated_data.pop('categoryChoices', [])
#
#         # Create the instance without categoryChoices
#         instance = GroomingCategoryList.objects.create(**validated_data)
#
#         # Assign categoryChoices to the instance
#         if category_choices_data:
#             instance.categoryChoices.set(category_choices_data)
#
#         # Handle file upload and size calculation
#         category_image = validated_data.get('categoryImage', None)
#         if category_image:
#             media_folder = os.path.join(settings.MEDIA_ROOT, 'veterinary_category_image')
#             if not os.path.exists(media_folder):
#                 os.makedirs(media_folder)
#
#             file_path = os.path.join(media_folder, category_image.name)
#             with open(file_path, 'wb+') as destination:
#                 for chunk in category_image.chunks():
#                     destination.write(chunk)
#
#             file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
#             instance.categoryImage = file_path
#             instance.categoryImage_size = round(file_size_in_mbs, 2)
#             instance.save()
#
#         return instance
#
#     def update(self, instance, validated_data):
#         # Extract categoryChoices from validated_data
#         category_choices_data = validated_data.pop('categoryChoices', [])
#
#         # Update fields
#         instance.subCategory = validated_data.get('subCategory', instance.subCategory)
#         instance.status = validated_data.get('status', instance.status)
#         instance.updatedAt = validated_data.get('updatedAt', instance.updatedAt)
#         instance.createdAt = validated_data.get('createdAt', instance.createdAt)
#
#         # Handle categoryChoices update
#         if category_choices_data:
#             instance.categoryChoices.set(category_choices_data)
#
#         # Handle file update
#         category_image = validated_data.get('categoryImage', None)
#         if category_image:
#             if instance.categoryImage and os.path.exists(instance.categoryImage.path):
#                 os.remove(instance.categoryImage.path)
#
#             media_folder = os.path.join(settings.MEDIA_ROOT, 'veterinary_category_image')
#             if not os.path.exists(media_folder):
#                 os.makedirs(media_folder)
#
#             file_path = os.path.join(media_folder, category_image.name)
#             with open(file_path, 'wb+') as destination:
#                 for chunk in category_image.chunks():
#                     destination.write(chunk)
#
#             file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
#             instance.categoryImage = file_path
#             instance.categoryImage_size = round(file_size_in_mbs, 2)
#
#         instance.save()
#         return instance


# class GroomingCategoryListSerializer(serializers.ModelSerializer):
#     categoryImage_size = serializers.CharField(required=False, read_only=True)
#
#     class Meta:
#         model = GroomingCategoryList
#         fields = '__all__'
#
#     def create(self, validated_data):
#         # Handle the file upload
#         category_image = validated_data.pop('categoryImage', None)
#         instance = GroomingCategoryList.objects.create(**validated_data)
#
#         if category_image:
#             # Define the media folder for the image
#             media_folder = os.path.join(settings.MEDIA_ROOT, 'veterinary_category_image')
#
#             # Check if the media folder exists, if not, create it
#             if not os.path.exists(media_folder):
#                 os.makedirs(media_folder)
#
#             # Create the full path for the file
#             file_path = os.path.join(media_folder, category_image.name)
#
#             # Save the file to the specified location
#             with open(file_path, 'wb+') as destination:
#                 for chunk in category_image.chunks():
#                     destination.write(chunk)
#
#             # Calculate the file size in MBs
#             file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
#
#             # Update the instance with the file path and size
#             instance.categoryImage = file_path
#             instance.categoryImage_size = round(file_size_in_mbs, 2)
#             instance.save()
#
#         return instance
#
#     def update(self, instance, validated_data):
#         # Update fields
#         instance.subCategory = validated_data.get('subCategory', instance.subCategory)
#         instance.status = validated_data.get('status', instance.status)
#         instance.updatedAt = validated_data.get('updatedAt', instance.updatedAt)
#         instance.createdAt = validated_data.get('createdAt', instance.createdAt)
#
#         # Handle serviceImage update
#         category_image = validated_data.get('categoryImage', None)
#         if category_image:
#             # Remove the old image file if it exists
#             if instance.categoryImage and os.path.exists(instance.categoryImage.path):
#                 os.remove(instance.categoryImage.path)
#
#             # Define the media folder for the new image
#             media_folder = os.path.join(settings.MEDIA_ROOT, 'veterinary_category_image')
#             if not os.path.exists(media_folder):
#                 os.makedirs(media_folder)
#
#             # Create the full path for the new file
#             file_path = os.path.join(media_folder, category_image.name)
#             with open(file_path, 'wb+') as destination:
#                 for chunk in category_image.chunks():
#                     destination.write(chunk)
#
#             # Calculate the file size in MBs
#             file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
#             instance.categoryImage = file_path
#             instance.categoryImage_size = round(file_size_in_mbs, 2)
#
#         instance.save()
#         return instance
