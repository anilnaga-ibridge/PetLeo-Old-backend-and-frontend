from django.urls import path
from Customers.views import CustomerCreateAPIView, FetchCustomerByIdAPIView, DeleteCustomerAPIView, FetchAllCustomerListAPIView, UpdateCustomerAPIView, SwitchStatusesAPIView
from .pets.views import CreatePetAPIView, UpdatePetAPIView, DeletePetAPIView, ListPetsByOwnerAPIView, FetchAllPetsAPI

"""
path('api/auth/Customer/...../"), etc,..
"""

urlpatterns = [
    path('add/', CustomerCreateAPIView.as_view(), name='create-customer'),
    path('update/', UpdateCustomerAPIView.as_view(), name='update-customer'),
    path('delete/', DeleteCustomerAPIView.as_view(), name='delete-customer'),
    path('fetchAll/', FetchAllCustomerListAPIView.as_view(), name='fetchAll-customer'),
    path('fetchById/', FetchCustomerByIdAPIView.as_view(), name='fetchById-customer'),
    path('switch/',  SwitchStatusesAPIView.as_view(), name='switch-status-customer'),

    path('Pet/add/', CreatePetAPIView.as_view(), name='create-pet'),
    path('Pet/update/', UpdatePetAPIView.as_view(), name='update-pet'),
    path('Pet/delete/', DeletePetAPIView.as_view(), name='delete-pet'),
    path('Pet/fetchAll/', ListPetsByOwnerAPIView.as_view(), name='fetchAll-pets/'),
    path('Pet/fetchPetsOnly/', FetchAllPetsAPI.as_view(), name='fetch-overallpets')
]
