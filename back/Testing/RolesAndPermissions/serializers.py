from rest_framework import serializers
from .models import Roles, RoleChildServicePermission


class RoleChildServicePermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoleChildServicePermission
        fields = ['child_service', 'can_view', 'can_view_globally', 'can_create', 'can_edit', 'can_delete']


class RolesSerializer(serializers.ModelSerializer):
    permissions = serializers.SerializerMethodField()
    title = serializers.CharField()
    role_name = serializers.CharField()
    sub_title = serializers.CharField()
    description = serializers.CharField()
    price = serializers.DecimalField(max_digits=10, decimal_places=2, allow_null=True)
    coupon_discount = serializers.CharField(max_length=255, allow_null=True)
    status = serializers.BooleanField(default=False)
    created_at = serializers.DateTimeField(source='createdAt', read_only=True)
    updated_at = serializers.DateTimeField(source='updatedAt', read_only=True)
    planStartDate = serializers.DateField()
    planEndDate = serializers.DateField()
    # plans = PlanSerializer(many=True, read_only=True)

    class Meta:
        model = Roles
        fields = ['id', 'role_name', 'title', 'sub_title', 'description', 'price', 'coupon_discount', 'planStartDate',  'status', 'created_at', 'updated_at', 'permissions', 'plans']

    def get_permissions(self, obj):
        permissions_by_service = {}
        role_permissions = RoleChildServicePermission.objects.filter(role=obj).select_related('child_service__service')

        for perm in role_permissions:
            service_name = perm.child_service.service.name
            if service_name not in permissions_by_service:
                permissions_by_service[service_name] = {
                    'service': service_name,
                    'permissions': {}
                }

            # Map database fields to API response fields
            permission_data = {
                "name": perm.child_service.name,
                "value": perm.child_service.value,
                "viewOnly": perm.can_view,
                "viewGlobally": perm.can_view_globally,
                "create": perm.can_create,
                "edit": perm.can_edit,
                "delete": perm.can_delete,
            }

            permissions_by_service[service_name]['permissions'][perm.child_service.value] = permission_data

        return list(permissions_by_service.values())

