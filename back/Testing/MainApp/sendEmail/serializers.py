from rest_framework import serializers
from ..models import MainUser


class SendVerifyEmailServiceProviderSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
    contact = serializers.CharField(required=True)
    contactName = serializers.CharField(required=True)

    def validate(self, data):
        contact = data.get('contact')
        contactName = data.get('contactName')
        email = data.get('email')

        try:
            user = MainUser.objects.get(contact=contact)
            user.contactName = contactName
            # user.email = email
        except MainUser.DoesNotExist:
            user = MainUser(contact=contact, contactName=contactName)

        data['user'] = user
        return data


# class SendVerifyEmailServiceProviderSerializer(serializers.Serializer):
#     email = serializers.EmailField(required=False)
#     contact = serializers.CharField(required=False)
#     contactName = serializers.CharField(required=True)
#     id = serializers.UUIDField(required=False)
#     is_verified = serializers.BooleanField(required=False)
#     # otp_created_at = serializers.DateTimeField(required=False)
#     # otp_expiry = serializers.DateTimeField(required=False)
#     role = serializers.CharField(default='admin')
#     user_role = serializers.CharField(default='serviceProvider')
#     avatar = serializers.ImageField(required=False)
#     avatar_size = serializers.CharField(required=False)
#     # services = ServiceSerializer(many=True, read_only=True)
#     is_email_verified = serializers.BooleanField(required=False)
#     is_businessOverview_verified = serializers.BooleanField(required=False)
#     is_businessDetails_verified = serializers.BooleanField(required=False)
#     is_allFields_verified = serializers.BooleanField(required=False)
#     current_step = serializers.CharField(required=False)
#     # is_email_verified = serializers.BooleanField(required=False)
#
#     def validate(self, data):
#         contact = data.get('contact')
#         contactName = data.get('contactName')
#         email = data.get('email')
#         # avatar = data.get('avatar')
#
#         if not contact or not contactName or not email:
#             raise serializers.ValidationError('Contact name, phone number, and email are required')
#
#         try:
#             user = MainUser.objects.get(contact=contact)
#             user.email = email  # Ensure email is updated if user exists
#             user.contactName = contactName
#             # user.avatar = avatar
#         except MainUser.DoesNotExist:
#             # Create a new user if not found
#             user = MainUser(contact=contact, contactName=contactName, email=email, avatar=avatar)
#
#         data['user'] = user
#         return data
