from rest_framework.permissions import BasePermission


class CustomLogoutPermission(BasePermission):
    """
    Custom permission class for the /api/auth/UserApp/logout/ endpoint.
    """

    def has_permission(self, request, view):
        """
        Check if the user has permission to access the logout endpoint.
        """
        # Check if the user is authenticated
        if not request.user.is_authenticated:
            return False

        # Add your custom permission logic here
        # For example, allow only users with a specific role to logout
        if request.user.role == 'admin':
            return True
        else:
            return False

        # You can add more complex logic here as needed
