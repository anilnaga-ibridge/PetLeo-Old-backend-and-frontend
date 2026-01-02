import datetime

from django.utils import timezone
from rest_framework import serializers

from ServiceProvider.models import MainUser
from Settings.models import BookingConfiguration


class BookingConfigSerializer(serializers.ModelSerializer):
    petBoardingAmountPerDay = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    petDaycareAmountPerDay = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    user = serializers.PrimaryKeyRelatedField(
        queryset=MainUser.objects.all(),  # Ensure this is properly defined
        required=False
    )

    class Meta:
        model = BookingConfiguration
        fields = '__all__'
        # fields = ['id', 'petBoardingAmountPerDay', 'petDaycareAmountPerDay', 'createdAt', 'updatedAt']
        read_only_fields = ['createdAt', 'updatedAt']

    def validate_name(self, value):
        user = self.context.get('user')  # Get the user from the context
        if BookingConfiguration.objects.filter(user=user, name=value).exists():
            raise serializers.ValidationError("A service facility with this name already exists for this user.")
        return value

    def create(self, validated_data):
        user = self.context.get('user')
        validated_data['user'] = user

        bookingConfiguration = BookingConfiguration.objects.create(**validated_data)
        return bookingConfiguration

    def update(self, instance, validated_data):
        user = self.context.get('user')
        validated_data['user'] = user
        instance.petBoardingAmountPerDay = validated_data.get('petBoardingAmountPerDay',
                                                              instance.petBoardingAmountPerDay)
        instance.petDaycareAmountPerDay = validated_data.get('petDaycareAmountPerDay', instance.petDaycareAmountPerDay)
        instance.updatedAt = timezone.now()

        instance.save()
        return instance
