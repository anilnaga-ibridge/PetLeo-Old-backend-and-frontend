from rest_framework import serializers
from MainApp.models import Services


class ServicesChoicesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Services
        fields = "__all__"
