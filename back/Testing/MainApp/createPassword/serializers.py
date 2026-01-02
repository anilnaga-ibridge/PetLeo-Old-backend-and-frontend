from rest_framework import serializers


class CreatePasswordSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    newPassword = serializers.CharField(min_length=8, write_only=True)

    def validate_newPassword(self, value):
        # Add custom password validation logic here if needed
        return value
