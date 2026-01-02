from rest_framework import serializers
from .models import FirebaseToken
from .models import Notification


class FirebaseTokenSerializer(serializers.ModelSerializer):
    class Meta:
        model = FirebaseToken
        fields = "__all__"


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'title', 'message', 'ticket', 'is_read', 'created_at']
