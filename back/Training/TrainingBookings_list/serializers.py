from rest_framework import serializers

from ServiceProvider.models import MainUser
from Training.models import TrainingBooking, Trainer, TrainingServiceFacility
from Customers.models import Pet, Customer


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = "__all__"  # Ensure all necessary fields are correctly handled.


class PetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pet
        fields = "__all__"  # Ensure all necessary fields are correctly handled.


class TrainerSerializer(serializers.ModelSerializer):  # Corrected to ModelSerializer
    class Meta:
        model = Trainer
        fields = "__all__"  # Ensure all necessary fields are correctly handled.


class TrainingServiceFacilitySerializer(serializers.ModelSerializer):
    class Meta:
        model = TrainingServiceFacility
        fields = "__all__"  # Ensure all necessary fields are correctly handled.


class TrainingBookingSerializer(serializers.ModelSerializer):
    trainingServiceFacility = serializers.PrimaryKeyRelatedField(
        queryset=TrainingServiceFacility.objects.all(),
        required=True
    )
    trainer = serializers.PrimaryKeyRelatedField(queryset=Trainer.objects.all())
    customer = serializers.PrimaryKeyRelatedField(queryset=Customer.objects.all())
    pet = serializers.PrimaryKeyRelatedField(queryset=Pet.objects.all())
    user = serializers.PrimaryKeyRelatedField(
        queryset=MainUser.objects.all(),  # Ensure this is properly defined
        required=False
    )

    class Meta:
        model = TrainingBooking
        # fields = [
        #     'id', 'trainer', 'customer', 'pet', 'trainingServiceFacility',
        #     'bookingDate', 'bookingTime', 'updatedAt', 'status', 'price',
        #     'paymentStatus', 'additionalInfo', 'createdAt', 'serial_number'
        # ]
        fields = "__all__"

    def validate_name(self, value):
        user = self.context['user']  # Get the user from the context
        if TrainingBooking.objects.filter(user=user, name=value).exists():
            raise serializers.ValidationError("A service facility with this name already exists for this user.")
        return value

    def create(self, validated_data):
        user = self.context.get('user')
        validated_data['user'] = user
        # Corrected to use the appropriate way to create an instance from validated data
        return TrainingBooking.objects.create(**validated_data)

    def update(self, instance, validated_data):
        # Updating instance fields with validated data
        instance.trainer = validated_data.get('trainer', instance.trainer)
        # instance.serial_number = validated_data.get('serial_number', instance.serial_number)
        instance.trainingServiceFacility = validated_data.get('trainingServiceFacility', instance.trainingServiceFacility)
        instance.customer = validated_data.get('customer', instance.customer)
        instance.pet = validated_data.get('pet', instance.pet)
        instance.booking_date_time = validated_data.get('booking_date_time', instance.booking_data_time)
        instance.booking_start = validated_data.get('booking_start', instance.booking_start)
        instance.booking_end = validated_data.get('booking_end', instance.booking_end)
        instance.updatedAt = validated_data.get('updatedAt', instance.updatedAt)
        instance.status = validated_data.get('status', instance.status)
        instance.price = validated_data.get('price', instance.price)
        instance.paymentStatus = validated_data.get('paymentStatus', instance.paymentStatus)
        instance.additionalInfo = validated_data.get('additionalInfo', instance.additionalInfo)
        instance.createdAt = validated_data.get('createdAt', instance.createdAt)
        instance.save()
        return instance
