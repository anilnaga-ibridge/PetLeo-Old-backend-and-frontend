import os
from rest_framework import serializers
from MainApp.models import AllCategories, VetSubCategoryList, Services
from django.conf import settings


# class VeterinaryCategoryChoiceSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = VeterinaryCategoryChoice
#         fields = "__all__"  # Include other necessary fields


# class VeterinaryCategoryListSerializer(serializers.ModelSerializer):
#     categoryChoiceId = serializers.PrimaryKeyRelatedField(queryset=VeterinaryCategoryChoice.objects.all())
#     categoryImage_size = serializers.CharField(required=False, read_only=True)
#     categoryChoices = serializers.PrimaryKeyRelatedField(
#         many=True,
#         queryset=VeterinaryCategoryChoice.objects.all(),
#         required=False
#     )
#
#     class Meta:
#         model = VeterinaryCategoryList
#         fields = '__all__'
#
#     def create(self, validated_data):
#         category_choices_data = validated_data.pop('categoryChoices', [])
#
#         instance = VeterinaryCategoryList.objects.create(**validated_data)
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


# class VeterinaryCategoryListSerializer(serializers.ModelSerializer):
#     categoryChoiceId = serializers.PrimaryKeyRelatedField(queryset=VeterinaryCategoryChoice.objects.all())
#     categoryImage_size = serializers.CharField(required=False, read_only=True)
#     categoryChoices = serializers.PrimaryKeyRelatedField(
#         many=True,
#         queryset=VeterinaryCategoryChoice.objects.all(),
#         required=False
#     )
#
#     class Meta:
#         model = VeterinaryCategoryList
#         fields = '__all__'
#
#     def create(self, validated_data):
#         # Extract categoryChoices from validated_data
#         category_choices_data = validated_data.pop('categoryChoices', [])
#
#         # Create the instance without categoryChoices
#         instance = VeterinaryCategoryList.objects.create(**validated_data)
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


# class VeterinaryCategoryListSerializer(serializers.ModelSerializer):
#     categoryImage_size = serializers.CharField(required=False, read_only=True)
#
#     class Meta:
#         model = VeterinaryCategoryList
#         fields = '__all__'
#
#     def create(self, validated_data):
#         # Handle the file upload
#         category_image = validated_data.pop('categoryImage', None)
#         instance = VeterinaryCategoryList.objects.create(**validated_data)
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

    class Meta:
        model = VetSubCategoryList
        fields = '__all__'

    def create(self, validated_data):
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

