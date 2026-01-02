import os
from rest_framework import serializers

from ServiceProvider.models import MainUser
from Walking.models import WalkingDurationList


class MainUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = MainUser
        fields = ['id', 'fullName', 'email', 'contact', 'services']


class WalkingDurationListSerializer(serializers.ModelSerializer):
    user = serializers.SerializerMethodField()
    # serial_number = serializers.IntegerField(required=False)
    hours = serializers.IntegerField(required=True)
    minutes = serializers.IntegerField(required=False, allow_null=True)
    price = serializers.CharField(required=False, allow_blank=True)
    status = serializers.BooleanField(required=False, default=True)
    # employee = serializers.PrimaryKeyRelatedField(queryset=SuperAdmin.objects.all())
    # user = serializers.PrimaryKeyRelatedField(
    #     queryset=MainUser.objects.all(),  # Ensure this is properly defined
    #     required=False
    # )

    class Meta:
        model = WalkingDurationList
        fields = '__all__'

    def validate_name(self, value):
        user = self.context['user']  # Get the user from the context
        if WalkingDurationList.objects.filter(user=user, name=value).exists():
            raise serializers.ValidationError("A service facility with this name already exists for this user.")
        return value

    def get_user(self, obj):
        user = self.context.get('user')
        if user:
            return MainUserSerializer(user).data
        return None

    def create(self, validated_data):
        user = self.context.get('user')
        validated_data['user'] = user
        return WalkingDurationList.objects.create(**validated_data)

    def update(self, instance, validated_data):
        instance.hours = validated_data.get('hours', instance.hours)
        # instance.serial_number = validated_data.get('serial_number', instance.serial_number)
        instance.minutes = validated_data.get('minutes', instance.minutes)
        instance.price = validated_data.get('price', instance.price)
        instance.status = validated_data.get('status', instance.status)
        # instance.employee = validated_data.get('employee', instance.employee)
        instance.updatedAt = validated_data.get('updatedAt', instance.updatedAt)
        instance.save()
        return instance
