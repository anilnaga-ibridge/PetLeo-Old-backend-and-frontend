# from django.contrib.auth.hashers import make_password
# from rest_framework import serializers
# from ..models import MainUser, Service
#
#
# class AllStepsUpdateSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = MainUser
#         fields = ('address', 'pincode', 'city', 'state', 'landmark', 'organization_name', 'organization_type',
#                   'password', 'business_registration_document', 'locationUrl')
#
#     def update(self, instance, validated_data):
#         # Update instance fields with validated data
#         # instance.address = validated_data.get('password', instance.address)
#         instance.address = validated_data.get('address', instance.address)
#         instance.pincode = validated_data.get('pincode', instance.pincode)
#         instance.city = validated_data.get('city', instance.city)
#         instance.state = validated_data.get('state', instance.state)
#         instance.landmark = validated_data.get('landmark', instance.landmark)
#         instance.locationUrl = validated_data.get('locationUrl', instance.locationUrl)
#         instance.organization_name = validated_data.get('organization_name', instance.organization_name)
#         instance.organizationEmail = validated_data.get('organizationEmail', instance.organizationEmail)
#         instance.organization_type = validated_data.get('organization_type', instance.organization_type)
#         instance.additional_or_training_certificates = validated_data.get('additional_or_training_certificates',
#                                                                           instance.additional_or_training_certificates)
#         instance.veterinary_license_info = validated_data.get('veterinary_license_info',
#                                                               instance.veterinary_license_info)
#         instance.services = ServiceSerializer(validated_data.services.all(), many=True).data
#
#         instance.save()
#
#         return instance
#
#
# class ServiceSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Service
#         fields = ['id', 'name', 'permission_codename']
from django.contrib.auth.hashers import make_password
from rest_framework import serializers
from rest_framework.utils import json

from MainApp.models import MainUser


# class ServiceSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Service
#         fields = ['id', 'name', 'permission_codename']


class AllStepsUpdateSerializer(serializers.ModelSerializer):
    # services = serializers.PrimaryKeyRelatedField(queryset=Service.objects.all(), many=True)
    # services = ServiceSerializer(many=True, required=False)
    # services = serializers.ListField(child=serializers.IntegerField(), write_only=True, required=False)
    # password = serializers.CharField(read_only=True)

    class Meta:
        model = MainUser
        fields = (
            'id', 'contactName', 'email', 'contact', 'role', 'user_role', 'token', 'is_verified', 'is_media_verified',
            'is_organization_verified', 'otp_created_at', 'otp_expiry', 'business_type', 'business_category',
            'business_description', 'business_pan', 'business_name', 'authorised_signatory_pan', 'pan_owner_name',
            'address', 'pincode', 'city', 'state', 'landmark', 'billing_label', 'operational_address', 'gstIn',
            'aadharCardNumber', 'business_registration_proof', 'company_pan_file', 'company_pan_file_size',
            'current_step', 'isAll_fields_verified'
        )
        # fields = '__all__'

    def update(self, instance, validated_data):
        # services = validated_data.pop('services', None)
        instance = super().update(instance, validated_data)
        # if services is not None:
        #     instance.services.set(services)
        instance.id = validated_data.get('id', instance.id)
        instance.token = validated_data.get('token', instance.token)
        instance.contactName = validated_data.get('contactName', instance.contactName)
        instance.email = validated_data.get('email', instance.email)
        instance.contact = validated_data.get('contact', instance.contact)
        instance.role = validated_data.get('role', instance.role)
        instance.user_role = validated_data.get('user_role', instance.user_role)
        instance.is_verified = validated_data.get('is_verified', instance.is_verified)
        instance.is_media_verified = validated_data.get('is_media_verified', instance.is_media_verified)
        instance.is_organization_verified = validated_data.get('is_organization_verified',
                                                               instance.is_organization_verified)
        instance.business_type = validated_data.get('business_type', instance.business_type)
        instance.business_category = validated_data.get('business_category', instance.business_category)
        # instance.password = make_password(validated_data.get('password', instance.password))
        instance.business_description = validated_data.get('business_description', instance.business_description)
        instance.business_pan = validated_data.get('business_pan', instance.business_pan)
        instance.business_name = validated_data.get('business_name', instance.business_name)
        instance.authorised_signatory_pan = validated_data.get('authorised_signatory_pan', instance.authorised_signatory_pan)
        instance.pan_owner_name = validated_data.get('pan_owner_name', instance.pan_owner_name)
        instance.billing_label = validated_data.get('billing_label', instance.billing_label)
        instance.address = validated_data.get('address', instance.address)
        instance.pincode = validated_data.get('pincode', instance.pincode)
        instance.city = validated_data.get('city', instance.city)
        instance.state = validated_data.get('state', instance.state)
        instance.landmark = validated_data.get('landmark', instance.landmark)
        instance.operational_address = validated_data.get('operational_address', instance.operational_address)
        instance.gstIn = validated_data.get('gstIn', instance.gstIn)
        instance.aadharCardNumber = validated_data.get('aadharCardNumber', instance.aadharCardNumber)
        instance.business_registration_proof = validated_data.get('business_registration_proof', instance.business_registration_proof)
        instance.company_pan_file = validated_data.get('company_pan_file', instance.company_pan_file)
        instance.company_pan_file_size = validated_data.get('company_pan_file_size', instance.company_pan_file_size)
        instance.current_step = validated_data.get('current_step', instance.current_step)
        instance.isAll_fields_verified = validated_data.get('isAll_fields_verified', instance.isAll_fields_verified)

        instance.save()
        return instance

    # def to_representation(self, instance):
    #     representation = super().to_representation(instance)
    #     representation['services'] = ServiceSerializer(instance.services.all(), many=True).data
    #     return representation
