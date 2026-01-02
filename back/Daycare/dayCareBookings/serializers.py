from rest_framework import serializers
from Daycare.models import DaycareTaker, DayCareBookings
from Customers.models import Customer, Pet
from ServiceProvider.models import MainUser


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = "__all__"  # Ensure all necessary fields are correctly handled.


class PetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pet
        fields = "__all__"  # Ensure all necessary fields are correctly handled.


class DaycareTakerSerializer(serializers.ModelSerializer):  # Corrected to ModelSerializer
    class Meta:
        model = DaycareTaker
        fields = "__all__"  # Ensure all necessary fields are correctly handled.


class DayCareBookingsSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=MainUser.objects.all())
    daycareTaker = serializers.PrimaryKeyRelatedField(queryset=DaycareTaker.objects.all())
    customer = serializers.PrimaryKeyRelatedField(queryset=Customer.objects.all())
    pet = serializers.PrimaryKeyRelatedField(queryset=Pet.objects.all())
    # serial_number = serializers.IntegerField(required=False)
    booking_start = serializers.CharField(required=True)
    booking_end = serializers.CharField(required=True)
    favouriteActivity = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    favouriteFood = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    price = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    dropAndPickupAddress = serializers.CharField(required=True)
    status = serializers.CharField(default='pending')
    paymentStatus = serializers.CharField(default='pending')
    updatedAt = serializers.DateTimeField(required=False)
    createdAt = serializers.DateTimeField(required=False)
    service = serializers.CharField(default='daycare')

    class Meta:
        model = DayCareBookings
        fields = '__all__'
    def create(self, validated_data):
        user = self.context.get('user')
        validated_data['user'] = user
        return DayCareBookings.objects.create(**validated_data)

    def update(self, instance, validated_data):
        # Updating instance fields with validated data
        instance.daycareTaker = validated_data.get('daycareTaker', instance.daycareTaker)
        instance.customer = validated_data.get('customer', instance.customer)
        instance.pet = validated_data.get('pet', instance.pet)
        instance.booking_end = validated_data.get('booking_end', instance.booking_end)
        instance.booking_start = validated_data.get('booking_start', instance.booking_start)
        # instance.pickupDate = validated_data.get('pickupDate', instance.pickupDate)
        # instance.pickupTime = validated_data.get('pickupTime', instance.pickupTime)
        instance.updatedAt = validated_data.get('updatedAt', instance.updatedAt)
        instance.status = validated_data.get('status', instance.status)
        instance.price = validated_data.get('price', instance.price)
        instance.paymentStatus = validated_data.get('paymentStatus', instance.paymentStatus)
        instance.additionalInfo = validated_data.get('additionalInfo', instance.additionalInfo)
        instance.favouriteActivity = validated_data.get('favouriteActivity', instance.favouriteActivity)
        instance.favouriteFood = validated_data.get('favouriteFood', instance.favouriteFood)
        instance.dropAndPickupAddress = validated_data.get('dropAndPickupAddress', instance.dropAndPickupAddress)
        instance.createdAt = validated_data.get('createdAt', instance.createdAt)
        instance.service = validated_data.get('service', instance.service)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()
        return instance
