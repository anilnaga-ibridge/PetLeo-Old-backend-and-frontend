from rest_framework import serializers
from MainApp.models import CustomerModel, PetModel, DaycareTaker, WalkingDurationList, DayCareBookings


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomerModel
        fields = "__all__"  # Ensure all necessary fields are correctly handled.


class PetSerializer(serializers.ModelSerializer):
    class Meta:
        model = PetModel
        fields = "__all__"  # Ensure all necessary fields are correctly handled.


class DaycareTakerSerializer(serializers.ModelSerializer):  # Corrected to ModelSerializer
    class Meta:
        model = DaycareTaker
        fields = "__all__"  # Ensure all necessary fields are correctly handled.


class DayCareBookingsSerializer(serializers.ModelSerializer):
    daycareTaker = serializers.PrimaryKeyRelatedField(queryset=DaycareTaker.objects.all())
    customer = serializers.PrimaryKeyRelatedField(queryset=CustomerModel.objects.all())
    pet = serializers.PrimaryKeyRelatedField(queryset=PetModel.objects.all())
    # bookingDate = serializers.DateField(required=True)
    # dropOffTime = serializers.TimeField(required=True)
    # pickupTime = serializers.TimeField(required=True)
    # favouriteActivity = serializers.CharField(required=False)
    # favouriteFood = serializers.CharField(required=False)
    # price = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    # dropAndPickupAddress = serializers.CharField(required=True)
    # totalAmount = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    # status = serializers.CharField(default='pending')
    # paymentStatus = serializers.CharField(default='pending')
    # updateAt = serializers.DateTimeField(required=False)
    # createdAt = serializers.DateTimeField(required=False)

    class Meta:
        model = DayCareBookings
        fields = ['id','daycareTaker', 'pet', 'customer', 'bookingDate', 'dropOffTime', 'pickupTime', 'favouriteActivity',
                  'favouriteFood', 'price', 'dropAndPickupAddress', 'totalAmount', 'status', 'paymentStatus',
                  'updatedAt',
                  'createdAt']

    def create(self, validated_data):
        # Corrected to use the appropriate way to create an instance from validated data
        return DayCareBookings.objects.create(**validated_data)

    def update(self, instance, validated_data):
        # Updating instance fields with validated data
        instance.daycareTaker = validated_data.get('daycareTaker', instance.daycareTaker)
        instance.customer = validated_data.get('customer', instance.customer)
        instance.pet = validated_data.get('pet', instance.pet)
        instance.bookingDate = validated_data.get('bookingDate', instance.bookingDate)
        instance.updatedAt = validated_data.get('updatedAt', instance.updatedAt)
        instance.status = validated_data.get('status', instance.status)
        instance.price = validated_data.get('price', instance.price)
        instance.paymentStatus = validated_data.get('paymentStatus', instance.paymentStatus)
        instance.additionalInfo = validated_data.get('additionalInfo', instance.additionalInfo)
        instance.favouriteActivity = validated_data.get('favouriteActivity', instance.favouriteActivity)
        instance.favouriteFood = validated_data.get('favouriteFood', instance.favouriteFood)
        instance.dropAndPickupAddress = validated_data.get('dropAndPickupAddress', instance.dropAndPickupAddress)
        instance.totalAmount = validated_data.get('totalAmount', instance.totalAmount)
        instance.save()
        return instance
