# # conf/permissions.py
# conf/permissions.py
from rest_framework import permissions
from ServiceProvider.models import MainUser
from SuperAdmin.models import SuperAdmin # Import your SuperAdmin model

class IsSuperAdmin(permissions.BasePermission):
    """
    Allows access only to super admins.
    """
    def has_permission(self, request, view):
        # A super admin is identified by being an instance of the SuperAdmin model
        # and being authenticated.
        return request.user and request.user.is_authenticated and isinstance(request.user, SuperAdmin)

class IsMainUserOrSuperAdmin(permissions.BasePermission):
    """
    Allows access to authenticated MainUsers (only for their own data)
    or to authenticated SuperAdmins (for any data).
    """
    def has_permission(self, request, view):
        # Allow if authenticated and is a SuperAdmin
        if request.user and request.user.is_authenticated and isinstance(request.user, SuperAdmin):
            return True
        
        # Allow if authenticated and is a MainUser,
        # but further check `has_object_permission` for ownership.
        if request.user and request.user.is_authenticated and isinstance(request.user, MainUser):
            return True
            
        return False # Deny if not authenticated or not a recognized user type

    def has_object_permission(self, request, view, obj):
        # This method is for object-level permissions, not directly used in this POST view
        # But it's good practice to include it if your views deal with specific objects.
        return True # We'll handle object permission in the view logic for userId
# from rest_framework import permissions

# class IsSuperAdmin(permissions.BasePermission):
#     """
#     Allows access only to super admins.
#     """
#     def has_permission(self, request, view):
#         return request.user and request.user.is_authenticated and \
#                hasattr(request.user, 'role') and request.user.role == 'superAdmin' # Or whatever field identifies SuperAdmin

# # Alternatively, check if the user object is an instance of SuperAdmin model
# # from SuperAdmin.models import SuperAdmin
# # class IsSuperAdmin(permissions.BasePermission):
# #     def has_permission(self, request, view):
# #         return request.user and request.user.is_authenticated and isinstance(request.user, SuperAdmin)