from rest_framework import serializers
from MainApp.models import TrainingBooking, CustomerModel, PetModel, Walker, WalkingDurationList, WalkingBooking


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomerModel
        fields = "__all__"  # Ensure all necessary fields are correctly handled.


class PetSerializer(serializers.ModelSerializer):
    class Meta:
        model = PetModel
        fields = "__all__"  # Ensure all necessary fields are correctly handled.


class WalkerSerializer(serializers.ModelSerializer):  # Corrected to ModelSerializer
    class Meta:
        model = Walker
        fields = "__all__"  # Ensure all necessary fields are correctly handled.


class WalkingDurationListSerializer(serializers.ModelSerializer):
    class Meta:
        model = WalkingDurationList
        fields = "__all__"  # Ensure all necessary fields are correctly handled.


class WalkingBookingSerializer(serializers.ModelSerializer):
    duration = serializers.PrimaryKeyRelatedField(
        queryset=WalkingDurationList.objects.all(),
        required=True
    )
    walker = serializers.PrimaryKeyRelatedField(queryset=Walker.objects.all())
    customer = serializers.PrimaryKeyRelatedField(queryset=CustomerModel.objects.all())
    pet = serializers.PrimaryKeyRelatedField(queryset=PetModel.objects.all())

    class Meta:
        model = WalkingBooking
        fields = [
            'id', 'walker', 'customer', 'pet', 'duration',
            'bookingDate', 'bookingTime', 'updatedAt', 'status', 'price',
            'paymentStatus', 'additionalInfo', 'createdAt', 'dropAndPickupAddress'
        ]

    def create(self, validated_data):
        # Corrected to use the appropriate way to create an instance from validated data
        return WalkingBooking.objects.create(**validated_data)

    def update(self, instance, validated_data):
        # Updating instance fields with validated data
        instance.walker = validated_data.get('walker', instance.walker)
        instance.duration = validated_data.get('duration', instance.duration)
        instance.customer = validated_data.get('customer', instance.customer)
        instance.pet = validated_data.get('pet', instance.pet)
        instance.bookingDate = validated_data.get('bookingDate', instance.bookingDate)
        instance.bookingTime = validated_data.get('bookingTime', instance.bookingTime)
        instance.updatedAt = validated_data.get('updatedAt', instance.updatedAt)
        instance.status = validated_data.get('status', instance.status)
        instance.price = validated_data.get('price', instance.price)
        instance.paymentStatus = validated_data.get('paymentStatus', instance.paymentStatus)
        instance.additionalInfo = validated_data.get('additionalInfo', instance.additionalInfo)
        instance.dropAndPickupAddress = validated_data.get('dropAndPickupAddress', instance.dropAndPickupAddress)
        instance.save()
        return instance
