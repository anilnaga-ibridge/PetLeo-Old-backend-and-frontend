import datetime

from django.utils import timezone
from rest_framework import serializers
from Settings.models import BookingConfiguration


class BookingConfigSerializer(serializers.Serializer):
    id = serializers.CharField(required=False)
    petBoardingAmountPerDay = serializers.DecimalField(max_digits=10, decimal_places=2, allow_null=True)
    createdAt = serializers.DateTimeField(required=False)
    updatedAt = serializers.DateTimeField(required=False)

    def create(self, validated_data):
        if 'createdAt' in validated_data and isinstance(validated_data['createdAt'], datetime.datetime):
            validated_data['createdAt'] = validated_data['createdAt'].date()
        if 'updatedAt' in validated_data and isinstance(validated_data['updatedAt'], datetime.datetime):
            validated_data['updatedAt'] = validated_data['updatedAt'].date()

        bookingConfiguration = BookingConfiguration.objects.create(**validated_data)
        return bookingConfiguration

    def update(self, instance, validated_data):
        instance.petBoardingAmountPerDay = validated_data.get('petBoardingAmountPerDay',
                                                              instance.petBoardingAmountPerDay)
        instance.updatedAt = timezone.now()

        instance.save()
        return instance
