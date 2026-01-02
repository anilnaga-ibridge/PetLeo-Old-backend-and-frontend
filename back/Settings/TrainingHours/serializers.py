from rest_framework import serializers

from ServiceProvider.models import MainUser
from Settings.models import TrainingHours


class BreakSerializer(serializers.Serializer):
    start = serializers.TimeField()
    end = serializers.TimeField()


class TrainingHoursSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField()
    day_of_week = serializers.CharField()
    opens_at = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    closes_at = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    breaks = serializers.ListField(child=serializers.DictField())
    user = serializers.PrimaryKeyRelatedField(
            queryset=MainUser.objects.all(),
            required=False
        )
    # firstEntry = serializers.BooleanField(default=False)

    class Meta:
        model = TrainingHours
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
        return TrainingHours.objects.create(**validated_data)

    def update(self, instance, validated_data):
        """Override update to handle updates."""
        instance.day_of_week = validated_data.get('day_of_week', instance.day_of_week)
        instance.opens_at = validated_data.get('opens_at', instance.opens_at)
        instance.closes_at = validated_data.get('closes_at', instance.closes_at)
        instance.is_day_off = validated_data.get('is_day_off', instance.is_day_off)
        instance.breaks = validated_data.get('breaks', instance.breaks)
        instance.save()
        return instance
