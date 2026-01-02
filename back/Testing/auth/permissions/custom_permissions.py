# # auth/permissions/custom_permissions.py

from rest_framework.permissions import BasePermission

class AllowSuperAdminOrAuthenticated(BasePermission):
    def has_permission(self, request, view):
        print(f"\n[PERMISSION] Checking: {view.__class__.__name__}")

        if request.user and request.user.is_authenticated:
            print("[PERMISSION] ✅ User is authenticated")
            return True

        if getattr(view, 'allow_superadmin_unauthenticated', False):
            # Extract role from header or middleware or request.user
            user_role = (
                request.headers.get('user-role') or
                getattr(request, 'user_role', None) or
                getattr(request.user, 'role', None) or
                None
            )

            if user_role == 'superAdmin':
                print("[PERMISSION] ✅ SuperAdmin access allowed by view flag")
                return True
            else:
                print("[PERMISSION] ❌ View allows unauthenticated access, but user is not superAdmin")

        print("[PERMISSION] ❌ Access denied")
        return False

#1 No security anyone can access
# from rest_framework.permissions import BasePermission

# class AllowSuperAdminOrAuthenticated(BasePermission):
#     def has_permission(self, request, view):
#         print(f"\n[PERMISSION] Checking: {view.__class__.__name__}")

#         if request.user and request.user.is_authenticated:
#             print("[PERMISSION] ✅ User is authenticated")
#             return True

#         if getattr(view, 'allow_superadmin_unauthenticated', False):
#             print("[PERMISSION] ✅ SuperAdmin access allowed by view flag")
#             return True

#         print("[PERMISSION] ❌ Access denied")
#         return False
