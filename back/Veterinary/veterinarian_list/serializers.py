import os
from rest_framework import serializers

from ServiceProvider.models import MainUser
from Settings.models import Commission
from Veterinary.models import Veterinarian, NewVetServiceList
from conf import settings
from SuperAdmin.models import StaffRoles, StaffRolesAndPermissions
from StaticServices.serializers import ServicesChoicesSerializer
from Subscription.models import Subscription


class VeterinarianListSerializer(serializers.ModelSerializer):
    commission = serializers.PrimaryKeyRelatedField(queryset=Commission.objects.all(), required=False)
    user = serializers.PrimaryKeyRelatedField(queryset=MainUser.objects.all(), required=False)
    serviceFacility = serializers.PrimaryKeyRelatedField(queryset=NewVetServiceList.objects.all(), many=True, required=False)
    staff_role = serializers.PrimaryKeyRelatedField(queryset=StaffRoles.objects.all(), many=True, required=False)
    roles_permissions = serializers.PrimaryKeyRelatedField(queryset=StaffRoles.objects.all(), required=False)
    services = serializers.PrimaryKeyRelatedField(queryset=ServicesChoicesSerializer.Meta.model.objects.all(),
                                                  many=True, required=False)
    services_details = ServicesChoicesSerializer(many=True, read_only=True)
    email = serializers.EmailField(required=False)
    subscriptions = serializers.PrimaryKeyRelatedField(queryset=Subscription.objects.all(), many=True, required=False)
    user_role = serializers.CharField(default='subuser')

    class Meta:
        model = Veterinarian
        fields = '__all__'

    def validate_fullName(self, value):
        user = self.context.get('user')
        if Veterinarian.objects.filter(fullName=value, user=user).exclude(pk=getattr(self.instance, 'pk', None)).exists():
            raise serializers.ValidationError("A veterinarian with this name already exists for this user.")
        return value

    def create(self, validated_data):
        user = self.context.get('user')
        validated_data['user'] = user

        avatar = validated_data.pop('avatar', None)
        service_facilities = validated_data.pop('serviceFacility', [])
        staff_roles = validated_data.pop('staff_role', [])
        subscriptions = validated_data.pop('subscriptions', [])
        roles_permissions = validated_data.get('roles_permissions', None)
        services = validated_data.pop('services', [])

        # Save avatar
        if avatar:
            relative_path, file_size = self.save_avatar(avatar)
            validated_data['avatar'] = relative_path
            validated_data['avatar_size'] = round(file_size, 2)

        vet = Veterinarian.objects.create(**validated_data)
        vet.serviceFacility.set(service_facilities)
        vet.staff_role.set(staff_roles)
        vet.subscriptions.set(subscriptions)

        # Assign services from role permissions if provided
        if roles_permissions:
            permissions = StaffRolesAndPermissions.objects.filter(role=roles_permissions)
            service_objs = [p.child_service.service for p in permissions]
            vet.services.set(set(service_objs))
        else:
            vet.services.set(services)

        return vet

    def update(self, instance, validated_data):
        service_facilities = validated_data.pop('serviceFacility', None)

        # Update all the basic fields
        instance.fullName = validated_data.get('fullName', instance.fullName)
        # instance.serial_number = validated_data.get('serial_number', instance.serial_number)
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

        # Update service facilities
        if service_facilities is not None:
            instance.serviceFacility.set(service_facilities)

        instance.save()
        return instance
    
    def save_avatar(self, avatar):
        import os
        from django.core.files.storage import default_storage

        path = default_storage.save(f'vet_avatars/{avatar.name}', avatar)
        size_mb = avatar.size / (1024 * 1024)
        return path, size_mb
    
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
        # data["user_role"] = instance.user_role

        return data


    # def to_representation(self, instance):
    #     data = super().to_representation(instance)
    #     services = instance.services.all()
    #     data['services_details'] = ServicesChoicesSerializer(services, many=True).data

    #     current_plan = instance.roles_permissions
    #     print('current_plan', current_plan)
    #     if current_plan:
    #         child_service_permissions = StaffRolesAndPermissions.objects.filter(role=current_plan)
    #     return data


# class VeterinarianListSerializer(serializers.ModelSerializer):
#     commission = serializers.PrimaryKeyRelatedField(
#         queryset=Commission.objects.all(),
#         required=False
#     )
#     user = serializers.PrimaryKeyRelatedField(
#         queryset=MainUser.objects.all(),
#         required=False
#     )
#     serviceFacility = serializers.PrimaryKeyRelatedField(
#         queryset=NewVetServiceList.objects.all(),
#         many=True,  # To handle multiple serviceFacility IDs
#         required=False
#     )
#     roles_permissions = serializers.PrimaryKeyRelatedField(queryset=StaffRoles.objects.all(), required=False)
#     services = serializers.PrimaryKeyRelatedField(queryset=ServicesChoicesSerializer.Meta.model.objects.all(),
#                                                   many=True, required=False)

#     # If you want to include detailed data of services
#     services_details = ServicesChoicesSerializer(many=True, read_only=True)
#     staff_role = serializers.PrimaryKeyRelatedField(
#     queryset=StaffRoles.objects.all(), many=True, required=False
# )
#     subscriptions = serializers.PrimaryKeyRelatedField(
#     queryset=Subscription.objects.all(), many=True, required=False
#     )
#     # is_main_user = serializers.BooleanField(default=False)
    
#     email = serializers.EmailField(required=False)

#     class Meta:
#         model = Veterinarian
#         fields = '__all__'

#     def validate_fullName(self, value):
#         user = self.context.get('user')
#         instance = self.instance

#         if Veterinarian.objects.filter(fullName=value, user=user).exclude(pk=getattr(instance, 'pk', None)).exists():
#             raise serializers.ValidationError('A veterinarian with this name already exists for this user.')
#         return value

#     def create(self, validated_data):
#         user = self.context.get('user')
#         validated_data['user'] = user
#         avatar_image = validated_data.pop('avatar', None)
#         service_facilities = validated_data.pop('serviceFacility', [])
#         staff_roles = validated_data.pop('staff_role', [])
#         subscriptions = validated_data.pop('subscriptions', [])
#         services = validated_data.pop('services', [])
#         roles_permissions = validated_data.get('roles_permissions', None)

#         if avatar_image:
#             relative_path, file_size_in_mbs = self.save_avatar(avatar_image)
#             validated_data['avatar'] = relative_path
#             validated_data['avatar_size'] = round(file_size_in_mbs, 2)

#         veterinarian = Veterinarian.objects.create(**validated_data)
#         veterinarian.serviceFacility.set(service_facilities)
#         veterinarian.staff_role.set(staff_roles)
#         veterinarian.subscriptions.set(subscriptions)

#        # ➕ Add services from roles_permissions
#         if roles_permissions:
#             permissions_qs = StaffRolesAndPermissions.objects.filter(role=roles_permissions)
            
#             # ✅ Get the parent service of each child_service
#             services_from_plan = list({
#                 perm.child_service.service
#                 for perm in permissions_qs
#                 if perm.child_service and perm.child_service.service
#             })

#             veterinarian.services.set(services_from_plan)
#         else:
#             veterinarian.services.set(services)

#         return veterinarian  # ✅ Now always returns here

    # def update(self, instance, validated_data):
    #     service_facilities = validated_data.pop('serviceFacility', None)

    #     # Update all the basic fields
    #     instance.fullName = validated_data.get('fullName', instance.fullName)
    #     # instance.serial_number = validated_data.get('serial_number', instance.serial_number)
    #     instance.email = validated_data.get('email', instance.email)
    #     instance.gender = validated_data.get('gender', instance.gender)
    #     instance.contact = validated_data.get('contact', instance.contact)
    #     instance.password = validated_data.get('password', instance.password)
    #     instance.petCareCenter = validated_data.get('petCareCenter', instance.petCareCenter)
    #     instance.aboutSelf = validated_data.get('aboutSelf', instance.aboutSelf)
    #     instance.expert = validated_data.get('expert', instance.expert)
    #     instance.facebookLink = validated_data.get('facebookLink', instance.facebookLink)
    #     instance.instagramLink = validated_data.get('instagramLink', instance.instagramLink)
    #     instance.twitterLink = validated_data.get('twitterLink', instance.twitterLink)
    #     instance.dribbleLink = validated_data.get('dribbleLink', instance.dribbleLink)
    #     instance.address = validated_data.get('address', instance.address)
    #     instance.latitudes = validated_data.get('latitudes', instance.latitudes)
    #     instance.longitudes = validated_data.get('longitudes', instance.longitudes)
    #     instance.verificationStatus = validated_data.get('verificationStatus', instance.verificationStatus)
    #     instance.blocked = validated_data.get('blocked', instance.blocked)
    #     instance.status = validated_data.get('status', instance.status)
    #     instance.createdAt = validated_data.get('createdAt', instance.createdAt)
    #     instance.reset_password_token = validated_data.get('reset_password_token', instance.reset_password_token)
    #     instance.reset_password_expiry = validated_data.get('reset_password_expiry', instance.reset_password_expiry)

    #     avatar_image = validated_data.pop('avatar', None)
    #     if avatar_image:
    #         # Remove the existing image if it exists
    #         current_image_path = str(instance.avatar)
    #         if current_image_path and os.path.exists(os.path.join(settings.MEDIA_ROOT, current_image_path)):
    #             os.remove(os.path.join(settings.MEDIA_ROOT, current_image_path))

    #         relative_path, file_size_in_mbs = self.save_avatar(avatar_image)
    #         instance.avatar = relative_path
    #         instance.avatar_size = round(file_size_in_mbs, 2)

    #     # Update service facilities
    #     if service_facilities is not None:
    #         instance.serviceFacility.set(service_facilities)

    #     instance.save()
    #     return instance

#     def save_avatar(self, avatar_image):
#         media_folder = os.path.join(settings.MEDIA_ROOT, 'Veterinarian_avatar')
#         if not os.path.exists(media_folder):
#             os.makedirs(media_folder)

#         file_path = os.path.join(media_folder, avatar_image.name)
#         with open(file_path, 'wb+') as destination:
#             for chunk in avatar_image.chunks():
#                 destination.write(chunk)

#         file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
#         relative_path = os.path.relpath(file_path, settings.MEDIA_ROOT)
#         return relative_path, file_size_in_mbs
    
#     def to_representation(self, instance):
#         data = super().to_representation(instance)
#         services = instance.services.all()
#         data['services_details'] = ServicesChoicesSerializer(services, many=True).data

#         roles_permissions = instance.roles_permissions
#         print('roles_permissions:', roles_permissions)
#         if roles_permissions:
#             child_service_permissions = StaffRolesAndPermissions.objects.filter(role=roles_permissions)
#         return data
