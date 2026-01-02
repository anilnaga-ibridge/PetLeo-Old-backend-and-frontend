from django.urls import path
from Users.Employees.views import (FetchAllServiceEmployeesData, AddServiceEmployeeAPIView,
                                   UpdateServiceEmployeeAPIView, DeleteServiceEmployeeAPIView,
                                   FetchServiceEmployeeByRoleAPIView, SwitchEmployeeStatusesAPIView)

"""
path('api/auth/Users/....')
"""

urlpatterns = [
    path('Employee/add/', AddServiceEmployeeAPIView.as_view(), name='add-new-employee'),
    path('Employee/update/', UpdateServiceEmployeeAPIView.as_view(), name='update-employee'),
    path('Employee/delete/', DeleteServiceEmployeeAPIView.as_view(), name='delete-employee'),
    path('Employee/fetchAll/', FetchAllServiceEmployeesData.as_view(), name='fetch-all-employees'),
    path('Employee/fetchByRole/', FetchServiceEmployeeByRoleAPIView.as_view(), name='fetch-By-role-employee'),
    path('Employee/switch/', SwitchEmployeeStatusesAPIView.as_view(), name='switch-status'),
]