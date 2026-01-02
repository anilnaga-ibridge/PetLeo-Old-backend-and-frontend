import os

from rest_framework import serializers
from MainApp.models import (GroomingBooking, CustomerModel, PetModel, Groomer, GroomingServiceList, AllCategories)


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomerModel
        fields = "__all__"  # Include other necessary fields


class PetSerializer(serializers.ModelSerializer):
    class Meta:
        model = PetModel
        fields = "__all__"  # Include other necessary fields


class TrainerSerializer(serializers.Serializer):
    class Meta:
        model = Groomer
        fields = "__all__"


class GroomingBookingSerializer(serializers.ModelSerializer):
    groomingServiceFacility = serializers.PrimaryKeyRelatedField(queryset=GroomingServiceList.objects.all())
    # groomingCategory = serializers.PrimaryKeyRelatedField(queryset=AllCategories.objects.all())
    class Meta:
        model = GroomingBooking
        fields = [
            'id', 'groomer', 'customer', 'pet', 'groomingServiceFacility',
            'bookingDate', 'bookingTime', 'updatedAt', 'status', 'price',
            'paymentStatus', 'additionalInfo', 'createdAt'
        ]

    def create(self, validated_data):
        return GroomingBooking.objects.create(**validated_data)

    def update(self, instance, validated_data):
        instance.groomer = validated_data.get('groomer', instance.groomer)
        # instance.groomingCategory = validated_data.get('groomingCategory', instance.groomingCategory)
        instance.groomingServiceFacility = validated_data.get('groomingServiceFacility', instance.groomingServiceFacility)
        instance.customer = validated_data.get('customer', instance.customer)
        instance.pet = validated_data.get('pet', instance.pet)
        instance.bookingDate = validated_data.get('bookingDate', instance.bookingDate)
        instance.bookingTime = validated_data.get('bookingTime', instance.bookingTime)
        instance.updatedAt = validated_data.get('updatedAt', instance.updatedAt)
        instance.status = validated_data.get('status', instance.status)
        instance.paymentStatus = validated_data.get('paymentStatus', instance.paymentStatus)
        instance.price = validated_data.get('price', instance.price)
        instance.additionalInfo = validated_data.get('additionalInfo', instance.additionalInfo)
        instance.createdAt = validated_data.get('createdAt', instance.createdAt)
        instance.save()
        return instance
