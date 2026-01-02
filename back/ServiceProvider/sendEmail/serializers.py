from rest_framework import serializers
from ServiceProvider.models import MainUser


class SendVerifyEmailServiceProviderSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
    contact = serializers.CharField(required=True)
    fullName = serializers.CharField(required=True)

    def validate(self, data):
        contact = data.get('contact')
        fullName = data.get('fullName')
        email = data.get('email')

        try:
            user = MainUser.objects.get(contact=contact)
            user.fullName = fullName
            # user.email = email
        except MainUser.DoesNotExist:
            user = MainUser(contact=contact, fullName=fullName)

        data['user'] = user
        return data