from django.contrib.auth import authenticate
from rest_framework import serializers
from MainApp.models import MainUser


# class AfterLaunchSerializer(serializers.ModelSerializer):
#     # fullname = serializers.CharField(required=False)
#     email = serializers.EmailField(required=False)
#     # gender = serializers.CharField(required=False)
#     # age = serializers.CharField(required=False)
#     id_card_front = serializers.FileField(required=False)
#     id_card_back = serializers.FileField(required=False)
#     business_registration_document = serializers.FileField(required=False)
# 
#     class Meta:
#         model = ServiceProvider
#         exclude = ['password', 'otp']  # Exclude sensitive fields


class AfterLaunchSerializer(serializers.Serializer):
    fullname = serializers.CharField(max_length=100, required=False)
    contact = serializers.CharField(max_length=10, required=False)
    email = serializers.EmailField(required=False)
    age = serializers.CharField(required=False)
    gender = serializers.CharField(required=False)
    id = serializers.UUIDField(read_only=True)
    role = serializers.CharField(read_only=True)
    # token = serializers.CharField(read_only=True)
    otp_created_at = serializers.DateTimeField(read_only=True)
    otp_expiry = serializers.DateTimeField(read_only=True)
    is_verified = serializers.BooleanField(default=False)
    is_media_verified = serializers.BooleanField(default=False)
    is_organization_verified = serializers.BooleanField(default=False)
    id_card_front = serializers.FileField(required=False)
    id_card_back = serializers.FileField(required=False)
    organization_name = serializers.CharField(max_length=100, required=False)
    organizationEmail = serializers.EmailField(max_length=100, required=False)
    organization_type = serializers.CharField(max_length=100, required=False)
    business_registration_document = serializers.FileField(required=False)
    address = serializers.JSONField(required=False)
    password = serializers.CharField(required=False)
    current_step=serializers.IntegerField(default=0)

    class Meta:
        model = MainUser
        exclude = 'password', 'otp'

    # def validate(self, data):
    #     print('data:', data)
    #     # email = data.get('email')
    #     contact = data.get('contact')
    #     # password = data.get('password')
    #     print('contact:', contact)
    #     # print('ServiceProvider.objects.get(email=email)', ServiceProvider.objects.get(email=email))
    #     if contact:
    #         try:
    #             service_provider = ServiceProvider.objects.get(contact=contact)
    #             print('service_provider:', service_provider)
    #         except ServiceProvider.DoesNotExist:
    #             raise serializers.ValidationError("User with this email does not exist.")
    #
    #         # user = authenticate(request=None, email=email, username=user.username, password=password)
    #         user = authenticate(contact=service_provider.contact)
    #         # print('authenticate(username=service_provider.username, password=password)', authenticate(username=service_provider.username, password=password))
    #         print('user:', user)
    #
    #         if not user:
    #             raise serializers.ValidationError("Unable to log in with provided credentials.")
    #     else:
    #         raise serializers.ValidationError("Must include 'phone_number'.")
    #
    #     data['user'] = user
    #     data['fullname'] = service_provider.fullname
    #     data['email'] = service_provider.email
    #     data['contact'] = service_provider.contact
    #     data['gender'] = service_provider.gender
    #     data['age'] = service_provider.age
    #     data['id'] = service_provider.id
    #     data['role'] = service_provider.role
    #     data['token'] = service_provider.token
    #     # data['status'] = service_provider.status
    #     data['is_verified'] = service_provider.is_verified
    #     data['is_media_verified'] = service_provider.is_media_verified
    #     data['is_organization_verified'] = service_provider.is_organization_verified
    #     data['id_card_front'] = service_provider.id_card_front
    #     data['id_card_back'] = service_provider.id_card_back
    #     data['organization_name'] = service_provider.organization_name
    #     data['organization_type'] = service_provider.organization_type
    #     data['business_registration_dont'] = service_provider.business_registration_document
    #     data['address'] = service_provider.address
    #     return data
