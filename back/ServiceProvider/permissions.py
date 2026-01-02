from rest_framework.permissions import BasePermission
from ServiceProvider.models import MainUser
from SuperAdmin.models import SuperAdmin

class IsSuperAdminOrMainUser(BasePermission):
    """
    Custom permission to allow access only to SuperAdmins or MainUsers.
    """
    def has_permission(self, request, view):
          return request.user.is_authenticated and (isinstance(request.user, MainUser) or isinstance(request.user, SuperAdmin))
        # user = request.user
        # if user and (isinstance(user, MainUser) or isinstance(user, SuperAdmin)):
        #     return True
        # return False
