# from rest_framework import serializers
#
# from ServiceProvider.models import MainUser
# from Settings.models import BusinessHours
#
#
# class BreakSerializer(serializers.Serializer):
#     start = serializers.TimeField()
#     end = serializers.TimeField()
#
#
# class BusinessHoursSerializer(serializers.ModelSerializer):
#     breaks = BreakSerializer(many=True)
#     user = serializers.PrimaryKeyRelatedField(
#         queryset=MainUser.objects.all(),  # Ensure this is properly defined
#         required=False
#     )
#
#     class Meta:
#         model = BusinessHours
#         fields = "__all__"
#
#     def validate_name(self, value):
#         user = self.context['user']  # Get the user from the context
#         if BusinessHours.objects.filter(user=user, name=value).exists():
#             raise serializers.ValidationError("A service facility with this name already exists for this user.")
#         return value
#
#     def create(self, validated_data):
#         user = self.context.get('user')
#         validated_data['user'] = user
#
#         business_hours = BusinessHours.objects.create(**validated_data)
#
#
#         return business_hours
#
#     def update(self, instance, validated_data):
#         breaks_data = validated_data.pop('breaks', [])
#
#         instance.day_of_week = validated_data.get('day_of_week', instance.day_of_week)
#         instance.opens_at = validated_data.get('opens_at', instance.opens_at)
#         instance.closes_at = validated_data.get('closes_at', instance.closes_at)
#         instance.is_day_off = validated_data.get('is_day_off', instance.is_day_off)
#
#         # Update breaks
#         instance.breaks = breaks_data
#         instance.save()
#         return instance
from rest_framework import serializers

from ServiceProvider.models import MainUser
from ..models import BusinessHours, GroomingHours


class BreakSerializer(serializers.Serializer):
    start = serializers.TimeField()
    end = serializers.TimeField()


class GroomingHoursSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField()
    day_of_week = serializers.CharField()
    opens_at = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    closes_at = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    breaks = serializers.ListField(child=serializers.DictField())
    user = serializers.PrimaryKeyRelatedField(
            queryset=MainUser.objects.all(),  # Ensure this is properly defined
            required=False
        )
    # firstEntry = serializers.BooleanField(default=False)

    class Meta:
        model = GroomingHours
        fields = "__all__"  # Include user in fields

    def validate(self, data):
        # If the day is a day off, ensure 'opens_at' and 'closes_at' are empty or null
        if data.get('is_day_off'):
            if data.get('opens_at') not in [None, '', '00:00'] or data.get('closes_at') not in [None, '', '00:00']:
                raise serializers.ValidationError("For days off, opens_at and closes_at must be empty or '00:00'.")
        return data

    def validate(self, data):
        # Check if breaks have valid start and end times
        for break_obj in data.get('breaks', []):
            start = break_obj.get('start')
            end = break_obj.get('end')
            if start >= end:
                raise serializers.ValidationError("Break start time must be before end time.")
        return data

    def create(self, validated_data):
        """Override create to add user to validated_data."""
        user = self.context.get('user')
        validated_data['user'] = user
        return GroomingHours.objects.create(**validated_data)

    def update(self, instance, validated_data):
        """Override update to handle updates."""
        instance.day_of_week = validated_data.get('day_of_week', instance.day_of_week)
        instance.opens_at = validated_data.get('opens_at', instance.opens_at)
        instance.closes_at = validated_data.get('closes_at', instance.closes_at)
        instance.is_day_off = validated_data.get('is_day_off', instance.is_day_off)
        instance.breaks = validated_data.get('breaks', instance.breaks)
        instance.save()
        return instance
