from rest_framework import serializers

from ServiceProvider.models import MainUser
from Walking.models import Walker, WalkingDurationList, WalkingBooking
from Customers.models import Customer, Pet


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = "__all__"  # Ensure all necessary fields are correctly handled.


class PetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pet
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
    user = serializers.PrimaryKeyRelatedField(
        queryset=MainUser.objects.all(),  # Ensure this is properly defined
        required=False
    )
    walker = serializers.PrimaryKeyRelatedField(queryset=Walker.objects.all())
    customer = serializers.PrimaryKeyRelatedField(queryset=Customer.objects.all())
    pet = serializers.PrimaryKeyRelatedField(queryset=Pet.objects.all())

    class Meta:
        model = WalkingBooking
        fields="__all__"
        # fields = [
        #     'id', 'walker', 'customer', 'pet', 'duration',
        #     'bookingDate', 'bookingTime', 'updatedAt', 'status', 'price',
        #     'paymentStatus', 'additionalInfo', 'createdAt', 'dropAndPickupAddress', 'serial_number'
        # ]

    # def validate_name(self, value):
    #     user = self.context['user']  # Get the user from the context
    #     if WalkingBooking.objects.filter(user=user, name=value).exists():
    #         raise serializers.ValidationError("A service facility with this name already exists for this user.")
    #     return value

    def create(self, validated_data):
        user = self.context.get('user')
        validated_data['user'] = user
        # Corrected to use the appropriate way to create an instance from validated data
        return WalkingBooking.objects.create(**validated_data)

    def update(self, instance, validated_data):
        # Updating instance fields with validated data
        instance.walker = validated_data.get('walker', instance.walker)
        # instance.serial_number = validated_data.get('serial_number', instance.serial_number)
        instance.duration = validated_data.get('duration', instance.duration)
        instance.customer = validated_data.get('customer', instance.customer)
        instance.pet = validated_data.get('pet', instance.pet)
        # instance.booking_date_time = validated_data.get('booking_date_time', instance.booking_date_time)
        instance.booking_start = validated_data.get('booking_start', instance.booking_start)
        instance.booking_end = validated_data.get('booking_end', instance.booking_end)
        instance.updatedAt = validated_data.get('updatedAt', instance.updatedAt)
        instance.status = validated_data.get('status', instance.status)
        instance.price = validated_data.get('price', instance.price)
        instance.paymentStatus = validated_data.get('paymentStatus', instance.paymentStatus)
        instance.additionalInfo = validated_data.get('additionalInfo', instance.additionalInfo)
        instance.dropAndPickupAddress = validated_data.get('dropAndPickupAddress', instance.dropAndPickupAddress)
        instance.save()
        return instance
