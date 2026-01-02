from rest_framework import serializers
from Boarding.models import Booking, Boarder, Customer, Pet, ServiceFacility
from ServiceProvider.models import MainUser


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = "__all__" # Include other necessary fields


class PetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pet
        fields = "__all__"  # Include other necessary fields


class BoarderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Boarder
        fields = "__all__"  # Include other necessary fields


class BoardingBookingSerializer(serializers.ModelSerializer):
    # id = serializers.IntegerField(read_only=True)
    user = serializers.PrimaryKeyRelatedField(queryset=MainUser.objects.all())
    # serial_number = serializers.IntegerField(required=False)
    customer = serializers.PrimaryKeyRelatedField(queryset=Customer.objects.all())
    pet = serializers.PrimaryKeyRelatedField(queryset=Pet.objects.all())
    boarder = serializers.PrimaryKeyRelatedField(queryset=Boarder.objects.all())
    additionalFacility = serializers.PrimaryKeyRelatedField(many=True, queryset=ServiceFacility.objects.all(), required=False)
    booking_start = serializers.DateTimeField()
    booking_end = serializers.DateTimeField()
    updatedAt = serializers.DateTimeField(required=False)
    status = serializers.CharField(required=False)
    paymentStatus = serializers.CharField(required=False)
    price = serializers.DecimalField(required=False, max_digits=10, decimal_places=2)
    dropAndPickupAddresses = serializers.CharField(required=True)
    additionalInfo = serializers.CharField(required=False, allow_null=True)
    createdAt = serializers.DateTimeField(required=False)
    service = serializers.CharField(default='boarding')

    class Meta:
        model = Booking
        fields = "__all__"

    def validate_name(self, value):
        user = self.context['user']  # Get the user from the context
        if Booking.objects.filter(user=user, name=value).exists():
            raise serializers.ValidationError("A service facility with this name already exists for this user.")
        return value

    def create(self, validated_data):
        user = self.context.get('user')
        validated_data['user'] = user
        additionalFacilities = validated_data.pop('additionalFacility', [])
        booking =  Booking.objects.create(**validated_data)
        booking.additionalFacility.set(additionalFacilities)
        return booking

    def update(self, instance, validated_data):
        additionalFacilities = validated_data.pop('additionalFacility', [])
        instance.boarder = validated_data.get('boarder', instance.boarder)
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
        
        if additionalFacilities is not None:
            instance.additionalFacility.set(additionalFacilities)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        instance.save()
        return instance
