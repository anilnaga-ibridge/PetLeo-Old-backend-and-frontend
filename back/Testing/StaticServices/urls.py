from django.urls import path
from StaticServices.views import ServicesForChoicesAPIView, FetchAllServicesAPIView

"""
path(api/auth/StaticServices/services/etc...)
"""

urlpatterns = [
    path('services/forDropdown/', ServicesForChoicesAPIView.as_view(), name='fetch-services-for-dropdown'),
    path('services/children/', FetchAllServicesAPIView.as_view(), name='fetch-services-children'),
]