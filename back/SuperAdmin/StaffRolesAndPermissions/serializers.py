from django.utils.text import slugify
from collections import defaultdict

from django.contrib.auth import get_user_model
from rest_framework import serializers
from SuperAdmin.models import StaffRoles, StaffRolesAndPermissions
from Plans.models import PlanChildServicePermission

class StaffRolesAndPermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = StaffRolesAndPermissions
        fields = ['child_service', 'can_view', 'can_view_globally', 'can_create', 'can_edit', 'can_delete']


class StaffRolesSerializer(serializers.ModelSerializer):
    User = get_user_model()
    permissions = serializers.SerializerMethodField()
    services = serializers.SerializerMethodField()
    staff_role_name = serializers.CharField(required=True)
    main_user_role = serializers.CharField(default='company')
    staff_service = serializers.CharField()
    description = serializers.CharField()
    created_at = serializers.DateTimeField(source='createdAt', read_only=True)
    updated_at = serializers.DateTimeField(source='updatedAt', read_only=True)
    created_by = serializers.EmailField(required=False)
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())

    class Meta:
        model = StaffRoles
        fields = ['id', 'staff_service', 'staff_role_name', 'user', 'main_user_role', 'description', 'created_by', 'created_at', 'updated_at', 'permissions', 'services']
    
    def get_permissions(self, obj):
        permissions_by_service = {}
         # Use the filtered_permissions list populated in the view
        role_permissions = getattr(obj, 'filtered_permissions', [])
        # role_permissions = StaffRolesAndPermissions.objects.filter(role=obj).select_related('child_service__service')

        for perm in role_permissions:
            service_name = perm.child_service.service.name
            if service_name not in permissions_by_service:
                permissions_by_service[service_name] = {
                    'service': service_name,
                    'permissions': []
                }

            permission_data = {
                "name": perm.child_service.name,
                "value": perm.child_service.value,
                "viewOnly": perm.can_view,
                "viewGlobally": perm.can_view_globally,
                "create": perm.can_create,
                "edit": perm.can_edit,
                "delete": perm.can_delete,
            }

            permissions_by_service[service_name]['permissions'].append(permission_data)

        return list(permissions_by_service.values())
    
    def get_services(self, obj):
        return self.get_permissions(obj)
    
    def validate(self, data):
        user = self.context['request'].user
        plan_services = user.get_active_plan_services()
        for service in data.get('child_services', []):
            if service not in plan_services:
                raise serializers.ValidationError(f"{service.name} is not part of your current subscription plan.")
        return data

    def create(self, validated_data):
        request = self.context['request']
        services_data = request.data.get('services', [])

        users = validated_data.pop('user', [])
        if not isinstance(users, list):
            users = [users]

        role_instance = StaffRoles.objects.create(
            main_user_role=validated_data.get('main_user_role'),
            service=validated_data.get('service', slugify(validated_data.get('service'))),
            description=validated_data.get('description', ''),
            is_default=validated_data.get('is_default', False),
            created_by=request.user.email
        )
        role_instance.user.set(users)

        # Save permissions
        for service in services_data:
            for perm in service.get("permissions", []):
                child_service = PlanChildServicePermission.objects.get(value=perm["value"])
                StaffRolesAndPermissions.objects.create(
                    role=role_instance,
                    child_service=child_service,
                    can_view=perm.get("viewOnly", False),
                    can_view_globally=perm.get("viewGlobally", False),
                    can_create=perm.get("create", False),
                    can_edit=perm.get("edit", False),
                    can_delete=perm.get("delete", False),
                )

        return role_instance

    def update(self, instance, validated_data):
        # Update all the basic fields
        instance.staff_service = validated_data.get('staff_service', instance.staff_service)
        instance.staff_role_name = validated_data.get('staff_role_name', instance.staff_role_name)
        # instance.serial_number = validated_data.get('serial_number', instance.serial_number)
        instance.main_user_role = validated_data.get('main_user_role', instance.main_user_role)
        instance.description = validated_data.get('description', instance.description)
        instance.user = validated_data.get('user', instance.user)
        instance.created_by = validated_data.get('created_by', instance.created_by)
        instance.created_at = validated_data.get('created_at', instance.created_at)
        instance.updated_at = validated_data.get('updated_at', instance.updated_at)
        instance.permissions = validated_data.get('permissions', instance.permissions)
        instance.services = validated_data.get('services', instance.services)

        instance.save()
        return instance
    