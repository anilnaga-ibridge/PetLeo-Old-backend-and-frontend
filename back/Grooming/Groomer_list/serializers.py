import os
from rest_framework import serializers
from Grooming.models import Groomer, GroomingServiceList, GroomingSubCategoryList
from ServiceProvider.models import MainUser
from Settings.models import Commission
from conf import settings
from SuperAdmin.models import StaffRoles
from StaticServices.serializers import ServicesChoicesSerializer
from SuperAdmin.models import StaffRolesAndPermissions

class GroomingCategoryListSerializer(serializers.ModelSerializer):
    groomingCategory = serializers.PrimaryKeyRelatedField(queryset=GroomingSubCategoryList.objects.all())
    categoryImage_size = serializers.CharField(required=False, read_only=True)

    class Meta:
        model = GroomingSubCategoryList
        fields = '__all__'


class GroomerListSerializer(serializers.ModelSerializer):
    commission = serializers.PrimaryKeyRelatedField(
        queryset=Commission.objects.all(),
        required=False
    )
    user = serializers.PrimaryKeyRelatedField(
        queryset=MainUser.objects.all(),
        required=False
    )
    serviceFacility = serializers.PrimaryKeyRelatedField(
        queryset=GroomingServiceList.objects.all(),
        many=True,  # To handle multiple serviceFacility IDs
        required=False
    )
    roles_permissions = serializers.PrimaryKeyRelatedField(queryset=StaffRoles.objects.all(), required=False)
    services = serializers.PrimaryKeyRelatedField(queryset=ServicesChoicesSerializer.Meta.model.objects.all(),
                                                  many=True, required=False)
    user_role = serializers.CharField(default='subuser')
    # If you want to include detailed data of services
    services_details = ServicesChoicesSerializer(many=True, read_only=True)
    is_verified = serializers.BooleanField(default=True)
    # is_main_user = serializers.BooleanField(default=False)

    class Meta:
        model = Groomer
        fields = '__all__'

    def validate_name(self, value):
        user = self.context['user']  # Get the user from the context
        if Groomer.objects.filter(user=user, fullName=value).exists():
            raise serializers.ValidationError("A veterinarian with this name already exists for this user.")
        return value

    def create(self, validated_data):
        user = self.context.get('user')
        staff_roles = validated_data.pop('staff_role', [])
        subscriptions = validated_data.pop('subscriptions', [])
        roles_permissions = validated_data.get('roles_permissions', None)
        services = validated_data.pop('services', [])
        validated_data['user'] = user
        avatar_image = validated_data.pop('avatar', None)
        service_facilities = validated_data.pop('serviceFacility', [])

        if avatar_image:
            relative_path, file_size_in_mbs = self.save_avatar(avatar_image)
            validated_data['avatar'] = relative_path
            validated_data['avatar_size'] = round(file_size_in_mbs, 2)

        groomer = Groomer.objects.create(**validated_data)
        groomer.serviceFacility.set(service_facilities)  # Set the related service facilities
        groomer.staff_role.set(staff_roles)
        groomer.subscriptions.set(subscriptions)
        # Assign services from role permissions if provided
        if roles_permissions:
            permissions = StaffRolesAndPermissions.objects.filter(role=roles_permissions)
            service_objs = [p.child_service.service for p in permissions]
            groomer.services.set(set(service_objs))
        else:
            groomer.services.set(services)
        return groomer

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

        return data



# class GroomerListSerializer(serializers.Serializer):
#     serviceFacility = serializers.PrimaryKeyRelatedField(queryset=GroomingServiceList.objects.all(), many=True, required=False)
#     commission = serializers.PrimaryKeyRelatedField(queryset=Commission.objects.all(), required=False)
#     user = serializers.PrimaryKeyRelatedField(
#         queryset=MainUser.objects.all(),  # Ensure this is properly defined
#         required=False
#     )
#     id = serializers.CharField(required=False)
#     serial_number = serializers.IntegerField(required=False)
#     fullName = serializers.CharField(required=True)
#     email = serializers.EmailField(required=True)
#     contact = serializers.CharField(required=True)
#     gender = serializers.CharField(required=False)
#     password = serializers.CharField(required=False, write_only=True)
#     # commission = serializers.JSONField(required=True)
#     petCareCenter = serializers.CharField(required=True)
#     aboutSelf = serializers.CharField(required=False, allow_blank=True, allow_null=True)
#     expert = serializers.CharField(required=False, allow_blank=True, allow_null=True)
#     facebookLink = serializers.URLField(required=False, allow_blank=True, allow_null=True)
#     instagramLink = serializers.URLField(required=False, allow_blank=True, allow_null=True)
#     twitterLink = serializers.URLField(required=False, allow_blank=True, allow_null=True)
#     dribbleLink = serializers.URLField(required=False, allow_blank=True, allow_null=True)
#     address = serializers.CharField(required=False, allow_blank=True, allow_null=True)
#     latitudes = serializers.CharField(required=False, allow_blank=True, allow_null=True)
#     longitudes = serializers.CharField(required=False, allow_blank=True, allow_null=True)
#     verificationStatus = serializers.BooleanField(required=False)
#     blocked = serializers.BooleanField(required=False)
#     status = serializers.BooleanField(required=False)
#     createdAt = serializers.DateTimeField(required=False)
#     reset_password_token = serializers.CharField(required=False)
#     reset_password_expiry = serializers.DateTimeField(required=False)
#     is_password_created = serializers.BooleanField(required=False)
#     role = serializers.CharField(required=False)
#     avatar = serializers.FileField(required=False, allow_null=True, allow_empty_file=True)
#     avatar_size = serializers.DecimalField(required=False, max_digits=10, decimal_places=2)
#
#     def validate_name(self, value):
#         user = self.context['user']  # Get the user from the context
#         if GroomingServiceList.objects.filter(user=user, name=value).exists():
#             raise serializers.ValidationError("A service facility with this name already exists for this user.")
#         return value
#
#     def create(self, validated_data):
#         user = self.context.get('user')
#         validated_data['user'] = user
#         service_facilities = validated_data.pop('serviceFacility', [])
#
#         avatar_image = validated_data.get('avatar', None)
#         if avatar_image:
#             media_folder = os.path.join(settings.MEDIA_ROOT, 'Groomer_avatar')
#             if not os.path.exists(media_folder):
#                 os.makedirs(media_folder)
#
#             file_path = os.path.join(media_folder, avatar_image.name)
#             with open(file_path, 'wb+') as destination:
#                 for chunk in avatar_image.chunks():
#                     destination.write(chunk)
#
#             file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
#             relative_path = os.path.relpath(file_path, settings.MEDIA_ROOT)
#             validated_data['avatar'] = relative_path
#             validated_data['avatar_size'] = round(file_size_in_mbs, 2)
#
#         groomer = Groomer.objects.create(**validated_data)
#         groomer.serviceFacility.set(service_facilities)  # Set the related service facilities
#         return groomer
#
#     def update(self, instance, validated_data):
#         service_facilities = validated_data.pop('serviceFacility', None)
#
#         instance.fullName = validated_data.get('fullName', instance.fullName)
#         instance.email = validated_data.get('email', instance.email)
#         instance.gender = validated_data.get('gender', instance.gender)
#         instance.contact = validated_data.get('contact', instance.contact)
#         instance.password = validated_data.get('password', instance.password)
#         instance.petCareCenter = validated_data.get('petCareCenter', instance.petCareCenter)
#         instance.aboutSelf = validated_data.get('aboutSelf', instance.aboutSelf)
#         instance.expert = validated_data.get('expert', instance.expert)
#         instance.facebookLink = validated_data.get('facebookLink', instance.facebookLink)
#         instance.instagramLink = validated_data.get('instagramLink', instance.instagramLink)
#         instance.twitterLink = validated_data.get('twitterLink', instance.twitterLink)
#         instance.dribbleLink = validated_data.get('dribbleLink', instance.dribbleLink)
#         instance.address = validated_data.get('address', instance.address)
#         instance.latitudes = validated_data.get('latitudes', instance.latitudes)
#         instance.longitudes = validated_data.get('longitudes', instance.longitudes)
#         instance.verificationStatus = validated_data.get('verificationStatus', instance.verificationStatus)
#         instance.blocked = validated_data.get('blocked', instance.blocked)
#         instance.status = validated_data.get('status', instance.status)
#         instance.createdAt = validated_data.get('createdAt', instance.createdAt)
#         instance.reset_password_token = validated_data.get('reset_password_token', instance.reset_password_token)
#         instance.reset_password_expiry = validated_data.get('reset_password_expiry', instance.reset_password_expiry)
#
#         avatar_image = validated_data.get('avatar', None)
#         if avatar_image:
#             # Remove the existing image if it exists
#             current_image_path = str(instance.avatar)
#             if current_image_path and os.path.exists(os.path.join(settings.MEDIA_ROOT, current_image_path)):
#                 os.remove(os.path.join(settings.MEDIA_ROOT, current_image_path))
#
#             media_folder = os.path.join(settings.MEDIA_ROOT, 'Groomer_avatar')
#             if not os.path.exists(media_folder):
#                 os.makedirs(media_folder)
#
#             file_path = os.path.join(media_folder, avatar_image.name)
#             with open(file_path, 'wb+') as destination:
#                 for chunk in avatar_image.chunks():
#                     destination.write(chunk)
#
#             file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
#             instance.avatar = os.path.relpath(file_path, settings.MEDIA_ROOT)  # Save relative path
#             instance.avatar_size = round(file_size_in_mbs, 2)
#
#             # Update service facilities
#             if service_facilities is not None:
#                 instance.serviceFacility.set(service_facilities)
#
#         instance.save()
#         return instance

# import os
# from rest_framework import serializers
#
# from Grooming.models import GroomingServiceList, Groomer
# from ServiceProvider.models import MainUser
# from Settings.models import Commission
# from Veterinary.models import Veterinarian, NewVetServiceList
# from conf import settings


# class VeterinarianListSerializer(serializers.ModelSerializer):
#     commission = serializers.PrimaryKeyRelatedField(
#         queryset=Commission.objects.all(),
#         required=False
#     )
#     user = serializers.PrimaryKeyRelatedField(
#         queryset=MainUser.objects.all(),  # Ensure this is properly defined
#         required=False
#     )
#
#     class Meta:
#         model = Veterinarian
#         fields = '__all__'
#
#     def validate_name(self, value):
#         user = self.context['user']  # Get the user from the context
#         if Veterinarian.objects.filter(user=user, name=value).exists():
#             raise serializers.ValidationError("A service facility with this name already exists for this user.")
#         return value
#
#     def create(self, validated_data):
#         user = self.context.get('user')
#         validated_data['user'] = user
#         avatar_image = validated_data.pop('avatar', None)
#         if avatar_image:
#             relative_path, file_size_in_mbs = self.save_avatar(avatar_image)
#             validated_data['avatar'] = relative_path
#             validated_data['avatar_size'] = round(file_size_in_mbs, 2)
#
#         veterinarian = Veterinarian.objects.create(**validated_data)
#         return veterinarian
#
#     def update(self, instance, validated_data):
#         # Update all the basic fields
#         instance.fullName = validated_data.get('fullName', instance.fullName)
#         instance.serial_number = validated_data.get('serial_number', instance.serial_number)
#         instance.email = validated_data.get('email', instance.email)
#         instance.gender = validated_data.get('gender', instance.gender)
#         instance.contact = validated_data.get('contact', instance.contact)
#         instance.password = validated_data.get('password', instance.password)
#         instance.petCareCenter = validated_data.get('petCareCenter', instance.petCareCenter)
#         instance.aboutSelf = validated_data.get('aboutSelf', instance.aboutSelf)
#         instance.expert = validated_data.get('expert', instance.expert)
#         instance.facebookLink = validated_data.get('facebookLink', instance.facebookLink)
#         instance.instagramLink = validated_data.get('instagramLink', instance.instagramLink)
#         instance.twitterLink = validated_data.get('twitterLink', instance.twitterLink)
#         instance.dribbleLink = validated_data.get('dribbleLink', instance.dribbleLink)
#         instance.address = validated_data.get('address', instance.address)
#         instance.latitudes = validated_data.get('latitudes', instance.latitudes)
#         instance.longitudes = validated_data.get('longitudes', instance.longitudes)
#         instance.verificationStatus = validated_data.get('verificationStatus', instance.verificationStatus)
#         instance.blocked = validated_data.get('blocked', instance.blocked)
#         instance.status = validated_data.get('status', instance.status)
#         instance.createdAt = validated_data.get('createdAt', instance.createdAt)
#         instance.serviceFacility = validated_data.get('serviceFacility', instance.serviceFacility)
#         instance.reset_password_token = validated_data.get('reset_password_token', instance.reset_password_token)
#         instance.reset_password_expiry = validated_data.get('reset_password_expiry', instance.reset_password_expiry)
#
#         avatar_image = validated_data.pop('avatar', None)
#         if avatar_image:
#             # Remove the existing image if it exists
#             current_image_path = str(instance.avatar)
#             if current_image_path and os.path.exists(os.path.join(settings.MEDIA_ROOT, current_image_path)):
#                 os.remove(os.path.join(settings.MEDIA_ROOT, current_image_path))
#
#             relative_path, file_size_in_mbs = self.save_avatar(avatar_image)
#             instance.avatar = relative_path
#             instance.avatar_size = round(file_size_in_mbs, 2)
#
#         instance.save()
#         return instance
#
#     def save_avatar(self, avatar_image):
#         media_folder = os.path.join(settings.MEDIA_ROOT, 'Veterinarian_avatar')
#         if not os.path.exists(media_folder):
#             os.makedirs(media_folder)
#
#         file_path = os.path.join(media_folder, avatar_image.name)
#         with open(file_path, 'wb+') as destination:
#             for chunk in avatar_image.chunks():
#                 destination.write(chunk)
#
#         file_size_in_mbs = os.path.getsize(file_path) / (1024 * 1024)
#         relative_path = os.path.relpath(file_path, settings.MEDIA_ROOT)
#         return relative_path, file_size_in_mbs