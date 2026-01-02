import os
from rest_framework import serializers
from MainApp.models import Veterinarian, NewVetServiceList
from conf import settings


# class VeterinaryCategoryChoiceSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = VeterinaryCategoryChoice
#         fields = ['id', 'name', 'display']


# class VeterinaryServiceChoiceSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = VeterinaryServiceChoice
#         fields = ['id', 'name', 'display']


class VeterinarianListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Veterinarian
        fields = '__all__'

    def create(self, validated_data):
        avatar_image = validated_data.pop('avatar', None)
        if avatar_image:
            relative_path, file_size_in_mbs = self.save_avatar(avatar_image)
            validated_data['avatar'] = relative_path
            validated_data['avatar_size'] = round(file_size_in_mbs, 2)

        veterinarian = Veterinarian.objects.create(**validated_data)
        return veterinarian

    def update(self, instance, validated_data):
        # Update all the basic fields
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

        avatar_image = validated_data.pop('avatar', None)
        if avatar_image:
            # Remove the existing image if it exists
            current_image_path = str(instance.avatar)
            if current_image_path and os.path.exists(os.path.join(settings.MEDIA_ROOT, current_image_path)):
                os.remove(os.path.join(settings.MEDIA_ROOT, current_image_path))

            relative_path, file_size_in_mbs = self.save_avatar(avatar_image)
            instance.avatar = relative_path
            instance.avatar_size = round(file_size_in_mbs, 2)

        instance.save()
        return instance

    def save_avatar(self, avatar_image):
        media_folder = os.path.join(settings.MEDIA_ROOT, 'Veterinarian_avatar')
        if not os.path.exists(media_folder):
            os.makedirs(media_folder)

        file_path = os.path.join(media_folder, avatar_image.name)
        with open(file_path, 'wb+') as destination:
            for chunk in avatar_image.chunks():
                destination.write(chunk)

        file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
        relative_path = os.path.relpath(file_path, settings.MEDIA_ROOT)
        return relative_path, file_size_in_mbs

