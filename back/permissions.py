# permissions.py
from rest_framework.permissions import BasePermission

class IsSuperAdminOrActiveMainUser(BasePermission):
    """Allow either SuperAdmin or active MainUser"""
    
    def has_permission(self, request, view):
        user = request.user
        return (
            user.is_authenticated and 
            (user.is_super_admin or 
             (user.is_main_user and user.activity_status == 'active'))
        )

class IsSuperAdminOrVerifiedMainUser(BasePermission):
    """Allow SuperAdmin or verified MainUser"""
    
    def has_permission(self, request, view):
        user = request.user
        return (
            user.is_authenticated and 
            (user.is_super_admin or 
             (user.is_main_user and user.is_email_verified))
        )
    

class IsSuperAdmin(BasePermission):
    """
    Allows access only to SuperAdmin users.
    """

    def has_permission(self, request, view):
        return getattr(request, 'is_superadmin', False) is True

    """_Then in your view:_
            permission_classes = [IsSuperAdmin]
        """


class IsAuthenticatedOrSuperAdmin(BasePermission):
    """
    Allow access to authenticated users (via middleware) or SuperAdmin.
    """

    def has_permission(self, request, view):
        return getattr(request, 'user_id', None) is not None or getattr(request, 'is_superadmin', False) is True

    """_Then in your view:_
            permission_classes = [IsAuthenticatedOrSuperAdmin]
    """