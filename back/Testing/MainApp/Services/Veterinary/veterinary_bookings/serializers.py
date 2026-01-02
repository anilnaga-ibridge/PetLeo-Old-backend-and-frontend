import os

from rest_framework import serializers
from MainApp.models import (VeterinaryBooking, AllCategories, CustomerModel, PetModel,
                            NewVetServiceList, Veterinarian)
from conf import settings


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomerModel
        fields = "__all__" # Include other necessary fields


class PetSerializer(serializers.ModelSerializer):
    class Meta:
        model = PetModel
        fields = "__all__"  # Include other necessary fields


class AllCategoriesSerializer(serializers.ModelSerializer):
    class Meta:
        model = AllCategories
        fields = "__all__"  # Include other necessary fields


class NewVetServiceListSerializer(serializers.Serializer):
    class Meta:
        model = NewVetServiceList
        fields = "__all__"


class VeterinarianSerializer(serializers.Serializer):
    class Meta:
        model = Veterinarian
        fields = "__all__"


# class VeterinaryBookingSerializer(serializers.Serializer):
#     id = serializers.IntegerField(read_only=True)
#     customer = serializers.PrimaryKeyRelatedField(queryset=CustomerModel.objects.all())
#     pet = serializers.PrimaryKeyRelatedField(queryset=PetModel.objects.all())
#     veterinarian = serializers.PrimaryKeyRelatedField(queryset=Veterinarian.objects.all())
#     veterinaryCategory = serializers.PrimaryKeyRelatedField(queryset=AllCategories.objects.all())
#     veterinaryService = serializers.PrimaryKeyRelatedField(queryset=NewVetServiceList.objects.all())
#     bookingDate = serializers.CharField(required=True)
#     bookingTime = serializers.CharField(required=True)
#     medicalReport = serializers.FileField(required=False, allow_null=True, allow_empty_file=True)
#     updatedAt = serializers.DateTimeField(required=False)
#     status = serializers.CharField(required=False)
#     price = serializers.DecimalField(required=False, max_digits=10, decimal_places=2, allow_null=True)
#     additionalInfo = serializers.CharField(required=False, allow_null=True)
#     reason = serializers.CharField(required=False, allow_null=True)
#     createdAt = serializers.DateTimeField(required=False)
#     paymentStatus = serializers.CharField(required=False)
#
#     class Meta:
#         model = VeterinaryBooking
#         fields = ['id', 'veterinarian', 'veterinaryCategory', 'customer', 'pet ', 'veterinaryService',
#                   'bookingDate', 'bookingTime', 'medicalReport', 'reason', 'updatedAt', 'status', 'price',
#                   'paymentStatus', 'additionalInfo', 'createdAt']
#
#     def create(self, validated_data):
#         medical_report = validated_data.get('medicalReport', None)
#         media_folder = os.path.join(settings.MEDIA_ROOT, 'veterinaryBooking_medicalReport')
#
#         if not os.path.exists(media_folder):
#             os.makedirs(media_folder)
#
#         if medical_report:
#             file_path = os.path.join(media_folder, medical_report.name)
#             with open(file_path, 'wb+') as destination:
#                 for chunk in medical_report.chunks():
#                     destination.write(chunk)
#
#             file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
#             validated_data['medicalReport'] = file_path
#             validated_data['medicalReport_size'] = round(file_size_in_mbs, 2)
#         return VeterinaryBooking.objects.create(**validated_data)
#
#     def update(self, instance, validated_data):
#         instance.veterinarian = validated_data.get('veterinarian', instance.veterinarian)
#         instance.veterinaryCategory = validated_data.get('veterinaryCategory', instance.veterinaryCategory)
#         instance.veterinaryService = validated_data.get('veterinaryService', instance.veterinaryService)
#         instance.customer = validated_data.get('customer', instance.customer)
#         instance.pet = validated_data.get('pet', instance.pet)
#         instance.bookingDate = validated_data.get('bookingDate', instance.bookingDate)
#         instance.bookingTime = validated_data.get('bookingTime', instance.bookingTime)
#         instance.reason = validated_data.get('reason', instance.reason)
#         # instance.medicalReport = validated_data.get('medicalReport', instance.medicalReport)
#         instance.updatedAt = validated_data.get('updatedAt', instance.updatedAt)
#         instance.status = validated_data.get('status', instance.status)
#         instance.price = validated_data.get('price', instance.price)
#         instance.additionalInfo = validated_data.get('additionalInfo', instance.additionalInfo)
#         instance.createdAt = validated_data.get('createdAt', instance.createdAt)
#
#         medical_report = validated_data.get('medicalReport', None)
#         if medical_report:
#             if instance.avatar and os.path.exists(instance.medicalReport.path):
#                 os.remove(instance.avatar)
#
#             media_folder = os.path.join(settings.MEDIA_ROOT, 'veterinaryBooking_medicalReport')
#             if not os.path.exists(media_folder):
#                 os.makedirs(media_folder)
#
#             file_path = os.path.join(media_folder, medical_report.name)
#             with open(file_path, 'wb+') as destination:
#                 for chunk in medical_report.chunks():
#                     destination.write(chunk)
#
#             file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
#             instance.medicalReport = file_path
#             instance.medicalReport_size = round(file_size_in_mbs, 2)
#
#         instance.save()
#         return instance
class VeterinaryBookingSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    customer = serializers.PrimaryKeyRelatedField(queryset=CustomerModel.objects.all())
    pet = serializers.PrimaryKeyRelatedField(queryset=PetModel.objects.all())
    veterinarian = serializers.PrimaryKeyRelatedField(queryset=Veterinarian.objects.all())
    vetCategory = serializers.PrimaryKeyRelatedField(queryset=AllCategories.objects.all())
    vetServiceFacility = serializers.PrimaryKeyRelatedField(queryset=NewVetServiceList.objects.all())
    bookingDate = serializers.CharField(required=True)
    bookingTime = serializers.CharField(required=True)
    medicalReport = serializers.FileField(required=False, allow_null=True, allow_empty_file=True)
    updatedAt = serializers.DateTimeField(required=False)
    status = serializers.CharField(required=False, allow_blank=True)
    price = serializers.DecimalField(required=False, max_digits=10, decimal_places=2, allow_null=True)
    additionalInfo = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    reason = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    createdAt = serializers.DateTimeField(required=False)
    paymentStatus = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = VeterinaryBooking
        fields = ['id', 'veterinarian', 'vetCategory', 'customer', 'pet', 'vetServiceFacility',
                  'bookingDate', 'bookingTime', 'medicalReport', 'reason', 'updatedAt', 'status', 'price',
                  'paymentStatus', 'additionalInfo', 'createdAt']

    def create(self, validated_data):
        medical_report = validated_data.pop('medicalReport', None)
        if medical_report:
            # Save the file and compute its size
            media_folder = os.path.join(settings.MEDIA_ROOT, 'veterinaryBooking_medicalReport')
            os.makedirs(media_folder, exist_ok=True)
            file_path = os.path.join(media_folder, medical_report.name)
            with open(file_path, 'wb+') as destination:
                for chunk in medical_report.chunks():
                    destination.write(chunk)
            file_size_in_mbs = round(os.path.getsize(file_path) / (1024 * 1024), 2)
            validated_data['medicalReport'] = file_path
            validated_data['medicalReport_size'] = file_size_in_mbs

        return VeterinaryBooking.objects.create(**validated_data)

    def update(self, instance, validated_data):
        # Handle update logic including file handling if a new file is uploaded
        medical_report = validated_data.pop('medicalReport', None)
        if medical_report:
            if instance.medicalReport and os.path.exists(instance.medicalReport.path):
                os.remove(instance.medicalReport.path)  # Remove old file
            media_folder = os.path.join(settings.MEDIA_ROOT, 'veterinaryBooking_medicalReport')
            os.makedirs(media_folder, exist_ok=True)
            file_path = os.path.join(media_folder, medical_report.name)
            with open(file_path, 'wb+') as destination:
                for chunk in medical_report.chunks():
                    destination.write(chunk)
            file_size_in_mbs = round(os.path.getsize(file_path) / (1024 * 1024), 2)
            instance.medicalReport = file_path
            instance.medicalReport_size = file_size_in_mbs

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()
        return instance