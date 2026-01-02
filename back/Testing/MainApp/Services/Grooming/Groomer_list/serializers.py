import os
from rest_framework import serializers
from MainApp.models import Groomer, GroomingServiceList, GroomingSubCategoryList
from conf import settings


class GroomingCategoryListSerializer(serializers.ModelSerializer):
    groomingCategory = serializers.PrimaryKeyRelatedField(queryset=GroomingSubCategoryList.objects.all())
    categoryImage_size = serializers.CharField(required=False, read_only=True)

    class Meta:
        model = GroomingSubCategoryList
        fields = '__all__'


class GroomerListSerializer(serializers.Serializer):
    serviceFacility = serializers.PrimaryKeyRelatedField(queryset=GroomingServiceList.objects.all())
    id = serializers.CharField(required=False)
    fullName = serializers.CharField(required=True)
    email = serializers.EmailField(required=True)
    contact = serializers.CharField(required=True)
    gender = serializers.CharField(required=False)
    password = serializers.CharField(required=False, write_only=True)
    commission = serializers.JSONField(required=True)
    petCareCenter = serializers.CharField(required=True)
    aboutSelf = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    expert = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    facebookLink = serializers.URLField(required=False, allow_blank=True, allow_null=True)
    instagramLink = serializers.URLField(required=False, allow_blank=True, allow_null=True)
    twitterLink = serializers.URLField(required=False, allow_blank=True, allow_null=True)
    dribbleLink = serializers.URLField(required=False, allow_blank=True, allow_null=True)
    address = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    latitudes = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    longitudes = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    verificationStatus = serializers.BooleanField(required=False)
    blocked = serializers.BooleanField(required=False)
    status = serializers.BooleanField(required=False)
    createdAt = serializers.DateTimeField(required=False)
    reset_password_token = serializers.CharField(required=False)
    reset_password_expiry = serializers.DateTimeField(required=False)
    is_password_created = serializers.BooleanField(required=False)
    role = serializers.CharField(required=False)
    avatar = serializers.FileField(required=False, allow_null=True, allow_empty_file=True)
    avatar_size = serializers.DecimalField(required=False, max_digits=10, decimal_places=2)

    def create(self, validated_data):
        avatar_image = validated_data.get('avatar', None)
        if avatar_image:
            media_folder = os.path.join(settings.MEDIA_ROOT, 'Groomer_avatar')
            if not os.path.exists(media_folder):
                os.makedirs(media_folder)

            file_path = os.path.join(media_folder, avatar_image.name)
            with open(file_path, 'wb+') as destination:
                for chunk in avatar_image.chunks():
                    destination.write(chunk)

            file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
            relative_path = os.path.relpath(file_path, settings.MEDIA_ROOT)
            validated_data['avatar'] = relative_path
            validated_data['avatar_size'] = round(file_size_in_mbs, 2)
        # avatar = validated_data.get('avatar', None)
        # media_folder = os.path.join(settings.MEDIA_ROOT, 'Veterinarian_avatar')
        #
        # if not os.path.exists(media_folder):
        #     os.makedirs(media_folder)
        #
        # if avatar:
        #     file_path = os.path.join(media_folder, avatar.name)
        #     with open(file_path, 'wb+') as destination:
        #         for chunk in avatar.chunks():
        #             destination.write(chunk)
        #
        #     file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
        #     validated_data['avatar'] = file_path
        #     validated_data['avatar_size'] = round(file_size_in_mbs, 2)

        groomer = Groomer.objects.create(**validated_data)
        return groomer

    def update(self, instance, validated_data):
        instance.fullName = validated_data.get('fullName', instance.fullName)
        instance.email = validated_data.get('email', instance.email)
        instance.gender = validated_data.get('gender', instance.gender)
        instance.contact = validated_data.get('contact', instance.contact)
        instance.password = validated_data.get('password', instance.password)
        instance.petCareCenter = validated_data.get('petCareCenter', instance.petCareCenter)
        instance.aboutSelf = validated_data.get('aboutSelf', instance.aboutSelf)
        instance.expert = validated_data.get('expert', instance.expert)
        instance.facebookLink = validated_data.get('facebookLink', instance.facebookLink)
        instance.instagramLink = validated_data.get('instagramLink', instance.instagramLink)
        instance.twitterLink = validated_data.get('twitterLink', instance.twitterLink)
        instance.dribbleLink = validated_data.get('dribbleLink', instance.dribbleLink)
        instance.address = validated_data.get('address', instance.address)
        instance.latitudes = validated_data.get('latitudes', instance.latitudes)
        instance.longitudes = validated_data.get('longitudes', instance.longitudes)
        instance.verificationStatus = validated_data.get('verificationStatus', instance.verificationStatus)
        instance.blocked = validated_data.get('blocked', instance.blocked)
        instance.status = validated_data.get('status', instance.status)
        instance.createdAt = validated_data.get('createdAt', instance.createdAt)
        instance.serviceFacility = validated_data.get('serviceFacility', instance.serviceFacility)
        instance.reset_password_token = validated_data.get('reset_password_token', instance.reset_password_token)
        instance.reset_password_expiry = validated_data.get('reset_password_expiry', instance.reset_password_expiry)

        avatar_image = validated_data.get('avatar', None)
        if avatar_image:
            # Remove the existing image if it exists
            current_image_path = str(instance.avatar)
            if current_image_path and os.path.exists(os.path.join(settings.MEDIA_ROOT, current_image_path)):
                os.remove(os.path.join(settings.MEDIA_ROOT, current_image_path))

            media_folder = os.path.join(settings.MEDIA_ROOT, 'Groomer_avatar')
            if not os.path.exists(media_folder):
                os.makedirs(media_folder)

            file_path = os.path.join(media_folder, avatar_image.name)
            with open(file_path, 'wb+') as destination:
                for chunk in avatar_image.chunks():
                    destination.write(chunk)

            file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
            instance.avatar = os.path.relpath(file_path, settings.MEDIA_ROOT)  # Save relative path
            instance.avatar_size = round(file_size_in_mbs, 2)

        instance.save()
        return instance

