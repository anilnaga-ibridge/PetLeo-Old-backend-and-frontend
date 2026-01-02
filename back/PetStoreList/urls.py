from django.urls import path
from PetStoreList.views import (AddNewPetStoreAPIView, UpdatePetStoreAPIView, DeletePetStoreAPIView,
                                FetchPetStoreByIdAPIView, FetchAllPetStoreListAPIView, SwitchPetStoreStatusesAPIView)
"""
path('api/auth/Service/etc..,,..')
"""

urlpatterns = [
    path('PetStore/add/', AddNewPetStoreAPIView.as_view(), name='add-pet-store'),
    path('PetStore/update/', UpdatePetStoreAPIView.as_view(), name='update-pet-store'),
    path('PetStore/delete/', DeletePetStoreAPIView.as_view(), name='delete-pet-store'),
    path('PetStore/fetchAll/', FetchAllPetStoreListAPIView.as_view(), name='fetchAll-pet-stores'),
    path('PetStore/switch/', SwitchPetStoreStatusesAPIView.as_view(), name='switch-pet-store'),
]