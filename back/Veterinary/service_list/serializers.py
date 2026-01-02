import os
from rest_framework import serializers

from ServiceProvider.models import MainUser
from Veterinary.models import (Veterinarian, VetSubCategoryList, NewVetServiceList, VetCategories)
from CreateCategoriesForAllServices.models import AllCategories
from conf import settings


class VetServiceListSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(
        queryset=MainUser.objects.all(),  # Ensure this is properly defined
        required=False
    )
    serial_number = serializers.IntegerField(required=False)
    category = serializers.PrimaryKeyRelatedField(queryset=VetCategories.objects.all())
    # subcategory = serializers.PrimaryKeyRelatedField(queryset=VetSubCategoryList.objects.all())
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

    def validate_name(self, value):
        user = self.context['user']  # Get the user from the context
        if NewVetServiceList.objects.filter(user=user, name=value).exists():
            raise serializers.ValidationError("A service facility with this name already exists for this user.")
        return value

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
        user = self.context.get('user')
        validated_data['user'] = user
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
