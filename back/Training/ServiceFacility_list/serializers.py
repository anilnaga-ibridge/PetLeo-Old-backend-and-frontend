import os
from rest_framework import serializers

from Boarding.Service_facility.serializers import MainUserSerializer
from ServiceProvider.models import MainUser
from Training.models import TrainingServiceFacility
from SuperAdmin.models import SuperAdmin
from conf import settings
import json


class SuperAdminSerializer(serializers.ModelSerializer):
    class Meta:
        model = SuperAdmin
        fields = ['id', 'first_name', 'last_name', 'email', 'role', 'contact']


class TrainingServiceFacilitySerializer(serializers.ModelSerializer):
    user = serializers.SerializerMethodField()
    # user = serializers.PrimaryKeyRelatedField(
    #     queryset=MainUser.objects.all(),  # Ensure this is properly defined
    #     required=False
    # )
    serviceName = serializers.CharField(required=True)
    # serial_number = serializers.IntegerField(required=False)
    serviceImage = serializers.FileField(required=False)
    avatar_size = serializers.DecimalField(required=False, max_digits=10, decimal_places=2)
    defaultPrice = serializers.DecimalField(required=True, max_digits=10, decimal_places=2)
    description = serializers.CharField(required=False)
    status = serializers.BooleanField(required=False)
    serviceDuration = serializers.JSONField(required=True)
    # employee = serializers.PrimaryKeyRelatedField(queryset=SuperAdmin.objects.all())

    class Meta:
        model = TrainingServiceFacility
        fields = '__all__'

    def get_user(self, obj):
        user = self.context.get('user')
        if user:
            return MainUserSerializer(user).data
        return None

    def validate_name(self, value):
        user = self.context['user']  # Get the user from the context
        if TrainingServiceFacility.objects.filter(user=user, name=value).exists():
            raise serializers.ValidationError("A service facility with this name already exists for this user.")
        return value

    def create(self, validated_data):
        user = self.context.get('user')
        validated_data['user'] = user
        service_duration = validated_data.get('serviceDuration', None)
        if isinstance(service_duration, str):
            service_duration = json.loads(service_duration)
        avatar_image = validated_data.get('avatar', None)
        if avatar_image:
            media_folder = os.path.join(settings.MEDIA_ROOT, 'Training_avatar')
            if not os.path.exists(media_folder):
                os.makedirs(media_folder)

            file_path = os.path.join(media_folder, avatar_image.name)
            with open(file_path, 'wb+') as destination:
                for chunk in avatar_image.chunks():
                    destination.write(chunk)

            file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
            relative_path = os.path.relpath(file_path, settings.MEDIA_ROOT)
            validated_data['avatar'] = relative_path
            validated_data['avatar_size'] = round(file_size_in_mbs, 2)

        instance = TrainingServiceFacility.objects.create(**validated_data)
        return instance

    def update(self, instance, validated_data):
        service_duration = validated_data.get('serviceDuration', None)
        if isinstance(service_duration, str):
            service_duration = json.loads(service_duration)  # Convert JSON string to Python object if needed

        # staff_data = validated_data.pop('staff', [])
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
        # instance.serial_number = validated_data.get('serial_number', instance.serial_number)
        instance.defaultPrice = validated_data.get('defaultPrice', instance.defaultPrice)
        instance.description = validated_data.get('description', instance.description)
        instance.serviceDuration = service_duration
        instance.status = validated_data.get('status', instance.status)
        instance.save()

        # if staff_data is not None:
        #     instance.staff.set(staff_data)

        return instance

# import os
# from rest_framework import serializers
# from Training.models import TrainingServiceFacility, SuperAdmin
# from conf import settings
# class SuperAdminSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = SuperAdmin
#         fields = ['id', 'first_name', 'last_name', 'email', 'role', 'contact']
#
#
# class TrainingServiceFacilitySerializer(serializers.ModelSerializer):
#     serviceName = serializers.CharField(required=True)
#     serviceImage = serializers.FileField(required=False)
#     avatar_size = serializers.DecimalField(required=False, max_digits=10, decimal_places=2)
#     defaultPrice = serializers.DecimalField(required=True, max_digits=10, decimal_places=2)
#     description = serializers.CharField(required=False)
#     status = serializers.BooleanField(required=False)
#     serviceDuration = serializers.CharField(required=True)
#     employee = serializers.PrimaryKeyRelatedField(queryset=SuperAdmin.objects.all())
#
#     class Meta:
#         model = TrainingServiceFacility
#         fields = '__all__'
#
#     def create(self, validated_data):
#         avatar_image = validated_data.get('avatar', None)
#         if avatar_image:
#             media_folder = os.path.join(settings.MEDIA_ROOT, 'Training_avatar')
#             if not os.path.exists(media_folder):
#                 os.makedirs(media_folder)
#
#             file_path = os.path.join(media_folder, avatar_image.name)
#             with open(file_path, 'wb+') as destination:
#                 for chunk in avatar_image.chunks():
#                     destination.write(chunk)
#
#             file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
#             relative_path = os.path.relpath(file_path, settings.MEDIA_ROOT)
#             validated_data['avatar'] = relative_path
#             validated_data['avatar_size'] = round(file_size_in_mbs, 2)
#
#         instance = TrainingServiceFacility.objects.create(**validated_data)
#         return instance
#
#     def update(self, instance, validated_data):
#         staff_data = validated_data.pop('staff', [])
#         service_image = validated_data.get('serviceImage', None)
#         if service_image:
#             if instance.serviceImage and os.path.exists(os.path.join(settings.MEDIA_ROOT, instance.serviceImage)):
#                 os.remove(os.path.join(settings.MEDIA_ROOT, instance.serviceImage))
#
#             media_folder = os.path.join(settings.MEDIA_ROOT, 'Grooming_Service_Images')
#             if not os.path.exists(media_folder):
#                 os.makedirs(media_folder)
#
#             file_path = os.path.join(media_folder, service_image.name)
#             with open(file_path, 'wb+') as destination:
#                 for chunk in service_image.chunks():
#                     destination.write(chunk)
#
#             file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
#             relative_path = os.path.relpath(file_path, settings.MEDIA_ROOT)
#             instance.serviceImage = relative_path
#             instance.grooming_service_image_size = round(file_size_in_mbs, 2)
#
#         instance.serviceName = validated_data.get('serviceName', instance.serviceName)
#         instance.defaultPrice = validated_data.get('defaultPrice', instance.defaultPrice)
#         instance.description = validated_data.get('description', instance.description)
#         instance.serviceDuration = validated_data.get('serviceDuration', instance.serviceDuration)
#         instance.status = validated_data.get('status', instance.status)
#         instance.save()
#
#         if staff_data is not None:
#             instance.staff.set(staff_data)
#
#         return instance