import os
from rest_framework import serializers
from MainApp.models import GroomingServiceList, Groomer, GroomingSubCategoryList, AllCategories
from conf import settings


class GroomingSubCategoryListSerializer(serializers.ModelSerializer):
    class Meta:
        model = GroomingSubCategoryList
        fields = "__all__"


class GroomingServiceListSerializer(serializers.ModelSerializer):
    groomingCategory = serializers.PrimaryKeyRelatedField(
        queryset=AllCategories.objects.all()  # Ensure this queryset includes all categories
    )
    serviceName = serializers.CharField(required=True)
    serviceImage = serializers.FileField(required=False)
    grooming_service_image_size = serializers.DecimalField(required=False, max_digits=10, decimal_places=2)
    defaultPrice = serializers.DecimalField(required=True, max_digits=10, decimal_places=2)
    description = serializers.CharField(required=False)
    status = serializers.BooleanField(required=False)
    serviceDuration = serializers.CharField(required=True)
    staff = serializers.PrimaryKeyRelatedField(
        queryset=Groomer.objects.all(), many=True, required=False, allow_null=True, allow_empty=True
    )

    class Meta:
        model = GroomingServiceList
        fields = '__all__'

    def validate_staff(self, value):
        # Convert value to an empty list if it's an empty string
        if value == [''] or value == '':
            return []

        # Ensure value is a list of UUIDs
        if not isinstance(value, list):
            raise serializers.ValidationError('Staff field must be a list of UUIDs.')

        return value

    def create(self, validated_data):
        staff_data = validated_data.pop('staff', [])
        service_image = validated_data.get('serviceImage', None)
        if service_image:
            media_folder = os.path.join(settings.MEDIA_ROOT, 'Grooming_Service_Images')
            if not os.path.exists(media_folder):
                os.makedirs(media_folder)

            file_path = os.path.join(media_folder, service_image.name)
            with open(file_path, 'wb+') as destination:
                for chunk in service_image.chunks():
                    destination.write(chunk)

            file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
            relative_path = os.path.relpath(file_path, settings.MEDIA_ROOT)
            validated_data['serviceImage'] = relative_path
            validated_data['grooming_service_image_size'] = round(file_size_in_mbs, 2)

        grooming_service = GroomingServiceList.objects.create(**validated_data)

        if staff_data:
            grooming_service.staff.set(staff_data)

        return grooming_service

    def update(self, instance, validated_data):
        staff_data = validated_data.pop('staff', [])
        service_image = validated_data.get('serviceImage', None)
        if service_image:
            if instance.serviceImage and os.path.exists(os.path.join(settings.MEDIA_ROOT, instance.serviceImage)):
                os.remove(os.path.join(settings.MEDIA_ROOT, instance.serviceImage))

            media_folder = os.path.join(settings.MEDIA_ROOT, 'Grooming_Service_Images')
            if not os.path.exists(media_folder):
                os.makedirs(media_folder)

            file_path = os.path.join(media_folder, service_image.name)
            with open(file_path, 'wb+') as destination:
                for chunk in service_image.chunks():
                    destination.write(chunk)

            file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
            relative_path = os.path.relpath(file_path, settings.MEDIA_ROOT)
            instance.serviceImage = relative_path
            instance.grooming_service_image_size = round(file_size_in_mbs, 2)

        instance.serviceName = validated_data.get('serviceName', instance.serviceName)
        instance.groomingCategory = validated_data.get('groomingCategory', instance.groomingCategory)
        instance.defaultPrice = validated_data.get('defaultPrice', instance.defaultPrice)
        instance.description = validated_data.get('description', instance.description)
        instance.serviceDuration = validated_data.get('serviceDuration', instance.serviceDuration)
        instance.status = validated_data.get('status', instance.status)
        instance.save()

        if staff_data is not None:
            instance.staff.set(staff_data)

        return instance

