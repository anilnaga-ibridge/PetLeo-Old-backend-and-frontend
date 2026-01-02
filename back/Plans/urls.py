from django.urls import path
from Plans.views import (CreatePlanWithPermissionsView, UpdatePlanAPIView, DeletePlanAPIView, FetchPlansByServiceAPIView,
                                       FetchAllPlansWithDetailsAPIView, SwitchPlanStatusAPIView, FilterPlansAPIView, FetchAllServicesByPlanIdAPIView)


"""
path(api/auth/SuperAdmin/Plans/....)
"""

urlpatterns = [
    path('add/', CreatePlanWithPermissionsView.as_view(), name='create-plan'),
    path('update/', UpdatePlanAPIView.as_view(), name='update-plan'),
    path('delete/', DeletePlanAPIView.as_view(), name='delete-plan'),
    path('filterPlans/', FilterPlansAPIView.as_view(), name='filter-plan'),
    path('fetchAllPlans/', FetchAllPlansWithDetailsAPIView.as_view(), name='fetchAll-plans'),
    # path('fetchPlanById/', FetchPlansByServiceAPIView.as_view(), name='fetchById-plan'),
    path('fetchByPlanId/', FetchAllServicesByPlanIdAPIView.as_view(), name='fetchById-plan'),
    path('switch/', SwitchPlanStatusAPIView.as_view(), name='switch-plan'),
]