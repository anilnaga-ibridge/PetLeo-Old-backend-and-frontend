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
        print("Checking IsSuperAdmin:", getattr(request, 'is_superadmin', 'Not found'))
        return getattr(request, 'is_superadmin', False)
    
    """_Then in your view:_
            permission_classes = [IsSuperAdmin]
        """

# 1
# class IsAuthenticatedOrSuperAdmin(BasePermission):
#     """
#     Allow access to authenticated users (via middleware) or SuperAdmin.
#     """

#     def has_permission(self, request, view):
#         return hasattr(request, 'user_id') or getattr(request, 'is_superadmin', False)
        
#     """_Then in your view:_
#             permission_classes = [IsAuthenticatedOrSuperAdmin]
#     """

class IsAuthenticatedOrSuperAdmin(BasePermission):
    def has_permission(self, request, view):
        return (
            hasattr(request, 'is_superadmin') and request.is_superadmin
        ) or (
            hasattr(request, 'user') and request.user is not None
        )


class HasUserRole(BasePermission):
    """
    Check if user's role matches any of the allowed roles.
    You define `allowed_roles = ['role1', 'role2']` in your view.
    """

    def has_permission(self, request, view):
        allowed_roles = getattr(view, 'allowed_roles', [])
        user_data = getattr(request, 'user_data', {})

        # Check for either `role` or `user_role` field
        user_role = user_data.get('user_role') or user_data.get('role')

        return user_role in allowed_roles
