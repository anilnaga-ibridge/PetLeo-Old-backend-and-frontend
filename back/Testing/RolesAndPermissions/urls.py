from django.urls import path
from RolesAndPermissions.views import (CreateRoleWithPermissionsView, UpdateRoleAPIView, DeleteRoleAPIView, FetchRolesByServiceAPIView,
                                       FetchAllRolesWithDetailsAPIView, SwitchRoleStatusAPIView, FilterRolesAPIView)


"""
path(api/auth/RolesAndPermissions/....)
"""

urlpatterns = [
    path('add/', CreateRoleWithPermissionsView.as_view(), name='create-role'),
    path('update/', UpdateRoleAPIView.as_view(), name='update-role'),
    path('delete/', DeleteRoleAPIView.as_view(), name='delete-role'),
    path('filterRoles/', FilterRolesAPIView.as_view(), name='filter-role'),
    path('fetchAllRoles/', FetchAllRolesWithDetailsAPIView.as_view(), name='fetchAll-role'),
    path('fetchRoleById/', FetchRolesByServiceAPIView.as_view(), name='fetchById-role'),
    path('switch/', SwitchRoleStatusAPIView.as_view(), name='switch-role'),
]