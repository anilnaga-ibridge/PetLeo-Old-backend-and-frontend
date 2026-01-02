import os

from rest_framework import serializers
from Boarding.models import Boarder
from ServiceProvider.models import MainUser
from conf import settings
from Settings.models import Commission, BookingConfiguration
from SuperAdmin.models import StaffRoles
from StaticServices.serializers import ServicesChoicesSerializer
from SuperAdmin.models import StaffRolesAndPermissions

class BookingConfigurationSerializer(serializers.ModelSerializer):
    class Meta:
        model = BookingConfiguration
        fields = '__all__'


class BoarderListSerializer(serializers.Serializer):
    commission = serializers.PrimaryKeyRelatedField(
        queryset=Commission.objects.all(),
        required=False
    )
    id = serializers.UUIDField(required=False)
    user = serializers.PrimaryKeyRelatedField(
        queryset=MainUser.objects.all(),  # Ensure this is properly defined
        required=False
    )
    # serial_number = serializers.IntegerField(required=False)
    fullName = serializers.CharField(required=True)
    email = serializers.EmailField(required=True)
    contact = serializers.CharField(required=True)
    gender = serializers.CharField(required=False)
    password = serializers.CharField(required=False, write_only=True)
    oneDayPrice = serializers.PrimaryKeyRelatedField(
        queryset=BookingConfiguration.objects.all(),
        required=False
    )
    oneDayPrice_details = BookingConfigurationSerializer(required=False)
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
    enableShop = serializers.BooleanField(required=False)
    createdAt = serializers.DateTimeField(required=False)
    reset_password_token = serializers.CharField(required=False)
    reset_password_expiry = serializers.DateTimeField(required=False)
    is_password_created = serializers.BooleanField(required=False)
    role = serializers.CharField(required=False)
    role_name = serializers.CharField(required=False)
    user_role = serializers.CharField(required=False)
    avatar = serializers.FileField(required=False)
    avatar_size = serializers.DecimalField(required=False, max_digits=10, decimal_places=2)
    roles_permissions = serializers.PrimaryKeyRelatedField(queryset=StaffRoles.objects.all(), required=False)
    services = serializers.PrimaryKeyRelatedField(queryset=ServicesChoicesSerializer.Meta.model.objects.all(),
                                                  many=True, required=False)
    user_role = serializers.CharField(default='subuser')
    services_details = ServicesChoicesSerializer(many=True, read_only=True)

    class Meta:
        model = Boarder
        fields = "__all__"

    def validate_fullName(self, value):
        user = self.context.get('user')
        if Boarder.objects.filter(fullName=value, user=user).exclude(pk=getattr(self.instance, 'pk', None)).exists():
            raise serializers.ValidationError("A veterinarian with this name already exists for this user.")
        return value

    def create(self, validated_data):
        user = self.context.get('user')
        validated_data['user'] = user
        
        staff_roles = validated_data.pop('staff_role', [])
        subscriptions = validated_data.pop('subscriptions', [])
        roles_permissions = validated_data.get('roles_permissions', None)
        services = validated_data.pop('services', [])

        boarder = Boarder.objects.create(**validated_data)
        
        boarder.staff_role.set(staff_roles)
        boarder.subscriptions.set(subscriptions)

        # Assign services from role permissions if provided
        if roles_permissions:
            permissions = StaffRolesAndPermissions.objects.filter(role=roles_permissions)
            service_objs = [p.child_service.service for p in permissions]
            boarder.services.set(set(service_objs))
        else:
            boarder.services.set(services)
        
        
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
            boarder.save()
        return boarder

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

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
        instance.oneDayPrice = validated_data.get('oneDayPrice', instance.oneDayPrice)
        instance.verificationStatus = validated_data.get('verificationStatus', instance.verificationStatus)
        instance.blocked = validated_data.get('blocked', instance.blocked)
        instance.status = validated_data.get('status', instance.status)
        instance.enableShop = validated_data.get('enableShop', instance.enableShop)
        instance.createdAt = validated_data.get('createdAt', instance.createdAt)
        instance.reset_password_token = validated_data.get('reset_password_token', instance.reset_password_token)
        instance.reset_password_expiry = validated_data.get('reset_password_expiry', instance.reset_password_expiry)
        instance.user_role = validated_data.get('user_role', instance.user_role)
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

    def to_representation(self, instance):
        data = super().to_representation(instance)

        # Add basic service details
        services = instance.services.all()
        data['services_details'] = ServicesChoicesSerializer(services, many=True).data

        formatted_services = []
        current_role = instance.roles_permissions

        if current_role:
            permissions = StaffRolesAndPermissions.objects.filter(role=current_role)\
                .select_related('child_service__service')

            service_map = {}

            for perm in permissions:
                service_name = perm.child_service.name
                service_value = perm.child_service.value

                if service_value not in service_map:
                    service_map[service_value] = {
                        "service": service_name,
                        "value": service_value,
                        "permissions": []
                    }

                service_map[service_value]["permissions"].append({
                    "name": service_name,
                    "value": service_value,
                    "create": perm.can_create,
                    "delete": perm.can_delete,
                    "edit": perm.can_edit,
                    "viewOnly": perm.can_view,
                    "viewGlobally": getattr(perm, 'can_view_globally', False)
                })

            formatted_services = list(service_map.values())

        data["services"] = formatted_services
        # data['user_role'] = instance.user_role

        return data

