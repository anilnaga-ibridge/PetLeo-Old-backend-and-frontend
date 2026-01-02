from rest_framework import serializers
from MainApp.models import TrainingBooking, CustomerModel, PetModel, Trainer, TrainingServiceFacility


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomerModel
        fields = "__all__"  # Ensure all necessary fields are correctly handled.


class PetSerializer(serializers.ModelSerializer):
    class Meta:
        model = PetModel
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
    customer = serializers.PrimaryKeyRelatedField(queryset=CustomerModel.objects.all())
    pet = serializers.PrimaryKeyRelatedField(queryset=PetModel.objects.all())

    class Meta:
        model = TrainingBooking
        fields = [
            'id', 'trainer', 'customer', 'pet', 'trainingServiceFacility',
            'bookingDate', 'bookingTime', 'updatedAt', 'status', 'price',
            'paymentStatus', 'additionalInfo', 'createdAt'
        ]

    def create(self, validated_data):
        # Corrected to use the appropriate way to create an instance from validated data
        return TrainingBooking.objects.create(**validated_data)

    def update(self, instance, validated_data):
        # Updating instance fields with validated data
        instance.trainer = validated_data.get('trainer', instance.trainer)
        instance.trainingServiceFacility = validated_data.get('trainingServiceFacility', instance.trainingServiceFacility)
        instance.customer = validated_data.get('customer', instance.customer)
        instance.pet = validated_data.get('pet', instance.pet)
        instance.bookingDate = validated_data.get('bookingDate', instance.bookingDate)
        instance.bookingTime = validated_data.get('bookingTime', instance.bookingTime)
        instance.updatedAt = validated_data.get('updatedAt', instance.updatedAt)
        instance.status = validated_data.get('status', instance.status)
        instance.price = validated_data.get('price', instance.price)
        instance.paymentStatus = validated_data.get('paymentStatus', instance.paymentStatus)
        instance.additionalInfo = validated_data.get('additionalInfo', instance.additionalInfo)
        instance.createdAt = validated_data.get('createdAt', instance.createdAt)
        instance.save()
        return instance
