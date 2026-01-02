from django.contrib.auth.hashers import make_password
from rest_framework import serializers
from ServiceProvider.models import MainUser


class AllStepsUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = MainUser
        fields = ('address', 'pincode', 'city', 'state', 'landmark', 'organization_name', 'organization_type',
                  'password', 'business_registration_document')

    def update(self, instance, validated_data):
        services = validated_data.pop('services', None)
        instance = super().update(instance, validated_data)
        if services is not None:
            instance.services.set(services)
        instance.id = validated_data.get('id', instance.id)
        # instance.token = validated_data.get('token', instance.token)
        instance.fullname = validated_data.get('fullname', instance.fullname)
        instance.email = validated_data.get('email', instance.email)
        instance.contact = validated_data.get('contact', instance.contact)
        instance.role = validated_data.get('role', instance.role)
        instance.user_role = validated_data.get('user_role', instance.user_role)
        instance.is_verified = validated_data.get('is_verified', instance.is_verified)
        instance.is_media_verified = validated_data.get('is_media_verified', instance.is_media_verified)
        instance.is_organization_verified = validated_data.get('is_organization_verified',
                                                               instance.is_organization_verified)
        instance.id_card_front = validated_data.get('id_card_front', instance.id_card_front)
        instance.id_card_back = validated_data.get('id_card_back', instance.id_card_back)
        instance.password = make_password(validated_data.get('password', instance.password))
        instance.organization_name = validated_data.get('organization_name', instance.organization_name)
        instance.organizationEmail = validated_data.get('organizationEmail', instance.organizationEmail)
        instance.business_registration_document = validated_data.get('business_registration_document',
                                                                     instance.business_registration_document)
        instance.additional_or_training_certificates = validated_data.get('additional_or_training_certificates',
                                                                          instance.additional_or_training_certificates)
        instance.veterinary_license_info = validated_data.get('veterinary_license_info',
                                                              instance.veterinary_license_info)
        instance.address = validated_data.get('address', instance.address)
        instance.pincode = validated_data.get('pincode', instance.pincode)
        instance.city = validated_data.get('city', instance.city)
        instance.state = validated_data.get('state', instance.state)
        instance.landmark = validated_data.get('landmark', instance.landmark)
        instance.locationUrl = validated_data.get('locationUrl', instance.locationUrl)
        instance.current_step = validated_data.get('current_step', instance.current_step)
        instance.isAll_fields_verified = validated_data.get('isAll_fields_verified', instance.isAll_fields_verified)

        instance.save()

        return instance


class MediaUploadSerializer(serializers.ModelSerializer):
    id_card_front = serializers.FileField(required=False)
    id_card_back = serializers.FileField(required=False)

    class Meta:
        model = MainUser
        fields = ('id_card_front', 'id_card_back')
