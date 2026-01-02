import datetime

from django.utils import timezone
from rest_framework import serializers
from Settings.models import DaycareBookingConfiguration


class BookingConfigSerializer(serializers.Serializer):
    id = serializers.CharField(required=False)
    petDaycareAmountPerDay = serializers.DecimalField(max_digits=10, decimal_places=2, allow_null=True)
    createdAt = serializers.DateTimeField(required=False)
    updatedAt = serializers.DateTimeField(required=False)

    def create(self, validated_data):
        # You don't need to convert to date since using DateTimeField
        booking_configuration = DaycareBookingConfiguration.objects.create(**validated_data)
        return booking_configuration

    def update(self, instance, validated_data):
        instance.petDaycareAmountPerDay = validated_data.get('petDaycareAmountPerDay', instance.petDaycareAmountPerDay)
        instance.updatedAt = timezone.now()
        instance.save()
        return instance

