import os

from rest_framework import serializers
from MainApp.models import BoarderList
from conf import settings


class BoarderListSerializer(serializers.Serializer):
    id = serializers.CharField(required=False)
    fullName = serializers.CharField(required=True)
    email = serializers.EmailField(required=True)
    contact = serializers.CharField(required=True)
    gender = serializers.CharField(required=False)
    password = serializers.CharField(required=False, write_only=True)
    oneDayPrice = serializers.DecimalField(required=True, max_digits=10, decimal_places=2)
    commission = serializers.JSONField(required=True)
    petCareCenter = serializers.CharField(required=True)
    aboutSelf = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    expert = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    facebookLink = serializers.URLField(required=False, allow_blank=True, allow_null=True)
    instagramLink = serializers.URLField(required=False, allow_blank=True, allow_null=True)
    twitterLink = serializers.URLField(required=False, allow_blank=True, allow_null=True)
    dribbleLink = serializers.URLField(required=False, allow_blank=True, allow_null=True)
    address = serializers.CharField(required=False,allow_blank=True, allow_null=True)
    latitudes = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    longitudes = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    verificationStatus = serializers.BooleanField(required=False)
    blocked = serializers.BooleanField(required=False)
    status = serializers.BooleanField(required=False)
    enableShop = serializers.BooleanField(required=False)
    createdAt = serializers.DateTimeField(required=False)
    reset_password_token = serializers.CharField(required=False)
    reset_password_expiry = serializers.DateTimeField(required=False)
    is_password_created = serializers.BooleanField(required=False)
    role = serializers.CharField(required=False)
    avatar = serializers.FileField(required=False)
    avatar_size = serializers.DecimalField(required=False, max_digits=10, decimal_places=2)

    class Meta:
        model = BoarderList
        fields = ['id', 'fullName', 'email', 'contact', 'password', 'commission', 'petCareCenter', 'gender',
                  'aboutSelf', 'expert', 'facebookLink', 'instagramLink', 'twitterLink', 'dribbleLink', 'address',
                  'latitudes', 'longitudes', 'enableShop', 'oneDayPrice', 'verificationStatus', 'blocked', 'status',
                  'createdAt', 'reset_password_token', 'reset_password_expiry', 'is_password_created', 'role', 'avatar',
                  'avatar_size']

    def create(self, validated_data):
        avatar_image = validated_data.get('avatar', None)
        if avatar_image:
            media_folder = os.path.join(settings.MEDIA_ROOT, 'Boarder_avatar')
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
        return BoarderList.objects.create(**validated_data)

    def update(self, instance, validated_data):
        instance.fullName = validated_data.get('fullName', instance.fullName)
        instance.email = validated_data.get('email', instance.email)
        instance.gender = validated_data.get('gender', instance.gender)
        instance.contact = validated_data.get('contact', instance.contact)
        instance.password = validated_data.get('password', instance.password)
        instance.commission = validated_data.get('commission', instance.commission)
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
        instance.oneDayPrice = validated_data.get('oneDayPrice', instance.oneDayPrice)
        instance.verificationStatus = validated_data.get('verificationStatus', instance.verificationStatus)
        instance.blocked = validated_data.get('blocked', instance.blocked)
        instance.status = validated_data.get('status', instance.status)
        instance.enableShop = validated_data.get('enableShop', instance.enableShop)
        instance.createdAt = validated_data.get('createdAt', instance.createdAt)
        instance.reset_password_token = validated_data.get('reset_password_token', instance.reset_password_token)
        instance.reset_password_expiry = validated_data.get('reset_password_expiry', instance.reset_password_expiry)

        instance.avatar = validated_data.get('avatar', instance.avatar)

        avatar_image = validated_data.get('avatar', None)
        if avatar_image:
            # Remove the existing image if exists
            current_image_path = str(instance.avatar)
            if current_image_path and os.path.exists(os.path.join(settings.MEDIA_ROOT, current_image_path)):
                os.remove(os.path.join(settings.MEDIA_ROOT, current_image_path))

            media_folder = os.path.join(settings.MEDIA_ROOT, 'Boarder_avatar')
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
