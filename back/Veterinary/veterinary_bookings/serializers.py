import os

from rest_framework import serializers

from ServiceProvider.models import MainUser
from Veterinary.models import (VeterinaryBooking, NewVetServiceList, Veterinarian, VetCategories)
from CreateCategoriesForAllServices.models import AllCategories
from Customers.models import Customer, Pet
from conf import settings


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = "__all__" # Include other necessary fields


class PetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pet
        fields = "__all__"  # Include other necessary fields


class AllCategoriesSerializer(serializers.ModelSerializer):
    class Meta:
        model = AllCategories
        fields = "__all__"  # Include other necessary fields


class NewVetServiceListSerializer(serializers.ModelSerializer):
    class Meta:
        model = NewVetServiceList
        fields = "__all__"


class VeterinarianSerializer(serializers.ModelSerializer):
    class Meta:
        model = Veterinarian
        fields = "__all__"

class VeterinaryBookingSerializer(serializers.ModelSerializer):
    # id = serializers.IntegerField(read_only=True)
    user = serializers.PrimaryKeyRelatedField(
        queryset=MainUser.objects.all(),  # Ensure this is properly defined
        required=False
    )
    # serial_number = serializers.IntegerField(required=False)
    customer = serializers.PrimaryKeyRelatedField(queryset=Customer.objects.all())
    pet = serializers.PrimaryKeyRelatedField(queryset=Pet.objects.all())
    veterinarian = serializers.PrimaryKeyRelatedField(queryset=Veterinarian.objects.all())
    vetCategory = serializers.PrimaryKeyRelatedField(queryset=VetCategories.objects.all())
    vetServiceFacility = serializers.PrimaryKeyRelatedField(queryset=NewVetServiceList.objects.all())
    booking_start = serializers.CharField(required=True)
    booking_end = serializers.CharField(required=True)
    # booking_date_time = serializers.DateTimeField(required=True)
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
        fields="__all__"

    def validate_name(self, value):
        user = self.context['user']  # Get the user from the context
        if VeterinaryBooking.objects.filter(user=user, name=value).exists():
            raise serializers.ValidationError("A service facility with this name already exists for this user.")
        return value

    def create(self, validated_data):
        user = self.context.get('user')
        validated_data['user'] = user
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
        instance.veterinarian = validated_data.get('veterinarian', instance.veterinarian)
        instance.customer = validated_data.get('customer', instance.customer)
        instance.pet = validated_data.get('pet', instance.pet)
        instance.booking_start = validated_data.get('booking_start', instance.booking_start)
        instance.booking_end = validated_data.get('booking_end', instance.booking_end)
        # instance.pickupDate = validated_data.get('pickupDate', instance.pickupDate)
        # instance.pickupTime = validated_data.get('pickupTime', instance.pickupTime)
        instance.updatedAt = validated_data.get('updatedAt', instance.updatedAt)
        instance.status = validated_data.get('status', instance.status)
        instance.paymentStatus = validated_data.get('paymentStatus', instance.paymentStatus)
        instance.price = validated_data.get('price', instance.price)
        instance.dropAndPickupAddresses = validated_data.get('dropAndPickupAddresses', instance.dropAndPickupAddresses)
        instance.additionalInfo = validated_data.get('additionalInfo', instance.additionalInfo)
        instance.createdAt = validated_data.get('createdAt', instance.createdAt)
        instance.service = validated_data.get('service', instance.service)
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