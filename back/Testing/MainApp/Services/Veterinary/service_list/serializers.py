"""
serviceName = models.CharField(max_length=55, null=True, blank=True)
    serviceDuration = models.CharField(default='', null=True, blank=True)
    serviceImage = models.FileField(upload_to='veterinary_service_image/', null=True, blank=True)
    defaultPrice = models.DecimalField(max_length=100, max_digits=100, decimal_places=2)
    category = models.CharField(default='', null=True, blank=True)
    description = models.CharField(default='', null=True, blank=True)
    status = models.BooleanField(default=False)
"""
import os
from rest_framework import serializers
from MainApp.models import (Veterinarian, AllCategories,
                            VetSubCategoryList, NewVetServiceList)
from conf import settings


# class VeterinaryServiceListSerializer(serializers.ModelSerializer):
#     categoryChoiceId = serializers.PrimaryKeyRelatedField(queryset=AllCategories.objects.all())
#     serviceName = serializers.CharField(required=True)
#     serviceImage = serializers.FileField(required=False)
#     veterinary_service_image_size = serializers.DecimalField(required=False, max_digits=10, decimal_places=2)
#     defaultPrice = serializers.DecimalField(required=True, max_digits=10, decimal_places=2)
#     description = serializers.CharField(required=False)
#     status = serializers.BooleanField(required=False)
#     serviceDuration = serializers.CharField(required=True)
#     staff = serializers.PrimaryKeyRelatedField(
#         queryset=Veterinarian.objects.all(), many=True, required=False, allow_null=True, allow_empty=True
#     )
#
#     class Meta:
#         model = NewVetServiceList
#         fields = '__all__'
#
#     def validate_staff(self, value):
#         # Convert value to an empty list if it's an empty string
#         if value == [''] or value == '':
#             return []
#
#         # Ensure value is a list of UUIDs
#         if not isinstance(value, list):
#             raise serializers.ValidationError('Staff field must be a list of UUIDs.')
#
#         return value
#
#     def create(self, validated_data):
#         staff_data = validated_data.pop('staff', [])
#         service_image = validated_data.pop('serviceImage', None)
#
#         if service_image:
#             validated_data['veterinary_service_image_size'] = round(service_image.size / (1024 * 1024), 2)
#
#         veterinary_service = VeterinaryServiceList.objects.create(**validated_data)
#
#         if staff_data:
#             veterinary_service.staff.set(staff_data)
#
#         return veterinary_service
#
#     def update(self, instance, validated_data):
#         staff_data = validated_data.pop('staff', [])
#         service_image = validated_data.get('serviceImage', None)
#
#         if service_image:
#             if instance.serviceImage and os.path.exists(instance.serviceImage.path):
#                 instance.serviceImage.delete()
#
#             instance.serviceImage = service_image
#             instance.veterinary_service_image_size = round(service_image.size / (1024 * 1024), 2)
#
#         instance.serviceName = validated_data.get('serviceName', instance.serviceName)
#         instance.defaultPrice = validated_data.get('defaultPrice', instance.defaultPrice)
#         # instance.category = validated_data.get('category', instance.category)
#         instance.description = validated_data.get('description', instance.description)
#         instance.serviceDuration = validated_data.get('serviceDuration', instance.serviceDuration)
#         instance.status = validated_data.get('status', instance.status)
#         instance.save()
#
#         if staff_data is not None:
#             instance.staff.set(staff_data)
#
#         return instance


# class VeterinaryServiceListSerializer(serializers.Serializer):
#     categoryChoiceId = serializers.PrimaryKeyRelatedField(queryset=VeterinaryCategoryChoice.objects.all())
#     serviceName = serializers.CharField(required=True)
#     serviceImage = serializers.FileField(required=False)
#     veterinary_service_image_size = serializers.DecimalField(required=False, max_digits=10, decimal_places=2)
#     defaultPrice = serializers.DecimalField(required=True, max_digits=10, decimal_places=2)
#     description = serializers.CharField(required=False)
#     status = serializers.BooleanField(required=False)
#     serviceDuration = serializers.CharField(required=True)
#
#     class Meta:
#         model = VeterinaryServiceList
#         fields = '__all__'
#
#     def create(self, validated_data):
#
#         # Handle the file upload
#         service_image = validated_data.get('serviceImage', None)
#         media_folder = os.path.join(settings.MEDIA_ROOT, 'veterinary_service_image')
#
#         # Check if the media folder exists, if not, create it
#         if not os.path.exists(media_folder):
#             os.makedirs(media_folder)
#
#         # Create the full path for the file
#         file_path = os.path.join(media_folder, service_image.name)
#
#         # Save the file to the specified location
#         with open(file_path, 'wb+') as destination:
#             for chunk in service_image.chunks():
#                 destination.write(chunk)
#
#         # Calculate the file size in MBs
#         file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
#
#         # Save the file path and size in the model
#         validated_data['serviceImage'] = file_path
#         validated_data['veterinary_service_image_size'] = round(file_size_in_mbs, 2)
#
#         # Create and return the VeterinaryServiceList instance
#         return VeterinaryServiceList.objects.create(**validated_data)
#
#     def update(self, instance, validated_data):
#         instance.serviceName = validated_data.get('serviceName', instance.serviceName)
#         # Handle serviceImage update
#         service_image = validated_data.get('serviceImage', None)
#         if service_image:
#             # Remove the old image file if it exists
#             if instance.serviceImage and os.path.exists(instance.serviceImage.path):
#                 os.remove(instance.serviceImage.path)
#
#             media_folder = os.path.join(settings.MEDIA_ROOT, 'veterinary_service_image')
#             if not os.path.exists(media_folder):
#                 os.makedirs(media_folder)
#
#             file_path = os.path.join(media_folder, service_image.name)
#             with open(file_path, 'wb+') as destination:
#                 for chunk in service_image.chunks():
#                     destination.write(chunk)
#
#             file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
#             instance.serviceImage = file_path
#             instance.veterinary_service_image_size = round(file_size_in_mbs, 2)
#         instance.defaultPrice = validated_data.get('defaultPrice', instance.defaultPrice)
#         instance.category = validated_data.get('category', instance.category)
#         instance.description = validated_data.get('description', instance.description)
#         instance.serviceDuration = validated_data.get('serviceDuration', instance.serviceDuration)
#         instance.status = validated_data.get('status', instance.status)
#         instance.createdAt = validated_data.get('createdAt', instance.createdAt)
#
#         instance.save()
#         return instance


class VetServiceListSerializer(serializers.ModelSerializer):
    category = serializers.PrimaryKeyRelatedField(queryset=AllCategories.objects.all())
    subcategory = serializers.PrimaryKeyRelatedField(queryset=VetSubCategoryList.objects.all())
    serviceName = serializers.CharField(required=True)
    serviceImage = serializers.FileField(required=False)
    veterinary_service_image_size = serializers.DecimalField(required=False, max_digits=10, decimal_places=2)
    defaultPrice = serializers.DecimalField(required=True, max_digits=10, decimal_places=2)
    description = serializers.CharField(required=False)
    status = serializers.BooleanField(required=False)
    serviceDuration = serializers.CharField(required=True)
    staff = serializers.PrimaryKeyRelatedField(
        queryset=Veterinarian.objects.all(), many=True, required=False, allow_null=True, allow_empty=True
    )

    class Meta:
        model = NewVetServiceList
        fields = '__all__'

    def validate_staff(self, value):
        # Convert value to an empty list if it's an empty string or contains an empty string
        if value in [[], [''], '']:
            return []

        # Ensure value is a list of UUIDs
        if not isinstance(value, list):
            raise serializers.ValidationError('Staff field must be a list of UUIDs.')

        return value

    def save_service_image(self, service_image):
        media_folder = os.path.join(settings.MEDIA_ROOT, 'veterinary_service_image')
        if not os.path.exists(media_folder):
            os.makedirs(media_folder)

        file_path = os.path.join(media_folder, service_image.name)
        with open(file_path, 'wb+') as destination:
            for chunk in service_image.chunks():
                destination.write(chunk)

        file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
        relative_path = os.path.relpath(file_path, settings.MEDIA_ROOT)
        return relative_path, round(file_size_in_mbs, 2)

    def create(self, validated_data):
        staff_data = validated_data.pop('staff', [])
        service_image = validated_data.pop('serviceImage', None)
        instance = NewVetServiceList.objects.create(**validated_data)

        if service_image:
            relative_path, size = self.save_service_image(service_image)
            instance.serviceImage = relative_path
            instance.veterinary_service_image_size = size

        if staff_data:
            instance.staff.set(staff_data)

        instance.save()
        return instance

    def update(self, instance, validated_data):
        staff_data = validated_data.pop('staff', [])
        service_image = validated_data.get('serviceImage', None)

        # Handle the service image update
        if service_image:
            # Remove the old image file if it exists
            if instance.serviceImage and os.path.exists(os.path.join(settings.MEDIA_ROOT, instance.serviceImage)):
                os.remove(os.path.join(settings.MEDIA_ROOT, instance.serviceImage))

            relative_path, size = self.save_service_image(service_image)
            instance.serviceImage = relative_path
            instance.veterinary_service_image_size = size

        # Update the instance with other fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if staff_data is not None:
            instance.staff.set(staff_data)

        instance.save()
        return instance
