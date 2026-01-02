import os
from rest_framework import serializers
from Grooming.models import (GroomingBooking, Customer, Pet, Groomer, GroomingServiceList, Categories)
from ServiceProvider.models import MainUser


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = "__all__"  # Include other necessary fields


class PetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pet
        fields = "__all__"  # Include other necessary fields


class GroomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Groomer
        fields = "__all__"

class GroomingServiceFaciltySerializer(serializers.ModelSerializer):
    class Meta:
        model = GroomingServiceList
        fields = "__all__"


class GroomingBookingSerializer(serializers.ModelSerializer):
    groomingServiceFacility = serializers.PrimaryKeyRelatedField(queryset=GroomingServiceList.objects.all())
    # groomingCategory = serializers.PrimaryKeyRelatedField(queryset=Categories.objects.all())
    user = serializers.PrimaryKeyRelatedField(
        queryset=MainUser.objects.all(),  # Ensure this is properly defined
        required=False
    )
    groomer = serializers.PrimaryKeyRelatedField(queryset=Groomer.objects.all())
    customer = serializers.PrimaryKeyRelatedField(queryset=Customer.objects.all())
    pet = serializers.PrimaryKeyRelatedField(queryset=Pet.objects.all())
    class Meta:
        model = GroomingBooking
        fields = "__all__"

    def create(self, validated_data):
        user = self.context.get('user')
        validated_data['user'] = user
        return GroomingBooking.objects.create(**validated_data)

    def update(self, instance, validated_data):
        instance.groomer = validated_data.get('groomer', instance.groomer)
        # instance.groomingCategory = validated_data.get('groomingCategory', instance.groomingCategory)
        instance.groomingServiceFacility = validated_data.get('groomingServiceFacility',
                                                              instance.groomingServiceFacility)
        instance.customer = validated_data.get('customer', instance.customer)
        instance.pet = validated_data.get('pet', instance.pet)
        instance.bookingDate = validated_data.get('bookingDate', instance.bookingDate)
        instance.bookingTime = validated_data.get('bookingTime', instance.bookingTime)
        instance.booking_start = validated_data.get('booking_start', instance.booking_start)
        instance.booking_end = validated_data.get('booking_end', instance.booking_end)
        instance.updatedAt = validated_data.get('updatedAt', instance.updatedAt)
        instance.status = validated_data.get('status', instance.status)
        instance.paymentStatus = validated_data.get('paymentStatus', instance.paymentStatus)
        instance.price = validated_data.get('price', instance.price)
        instance.additionalInfo = validated_data.get('additionalInfo', instance.additionalInfo)
        instance.createdAt = validated_data.get('createdAt', instance.createdAt)
        instance.save()
        return instance
