import os
from rest_framework import serializers
from MainApp.models import SuperAdmin, WalkingDurationList
from conf import settings


class SuperAdminSerializer(serializers.ModelSerializer):
    class Meta:
        model = SuperAdmin
        fields = ['id', 'first_name', 'last_name', 'email', 'role', 'contact']


class WalkingDurationListSerializer(serializers.ModelSerializer):
    hours = serializers.IntegerField(required=True)
    minutes = serializers.IntegerField(required=False, allow_null=True)
    price = serializers.CharField(required=False, allow_blank=True)
    status = serializers.BooleanField(required=False, default=True)
    employee = serializers.PrimaryKeyRelatedField(queryset=SuperAdmin.objects.all())

    class Meta:
        model = WalkingDurationList
        fields = '__all__'

    def create(self, validated_data):
        return WalkingDurationList.objects.create(**validated_data)

    def update(self, instance, validated_data):
        instance.hours = validated_data.get('hours', instance.hours)
        instance.minutes = validated_data.get('minutes', instance.minutes)
        instance.price = validated_data.get('price', instance.price)
        instance.status = validated_data.get('status', instance.status)
        instance.employee = validated_data.get('employee', instance.employee)
        instance.updatedAt = validated_data.get('updatedAt', instance.updatedAt)
        instance.save()
        return instance
