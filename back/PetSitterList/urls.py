from django.urls import path
from PetSitterList.views import (FetchPetSitterByIdAPIView, FetchAllPetSitterListAPIView, SwitchPetSitterStatusesAPIView,
                                 AddNewPetSitterAPIView, UpdatePetSitterAPIView, DeletePetSitterAPIView)

"""
path('api/auth/Service/etc..,,..')
"""

urlpatterns = [
    path('PetSitter/add/', AddNewPetSitterAPIView.as_view(), name='add-pet-sitter'),
    path('PetSitter/update/', UpdatePetSitterAPIView.as_view(), name='update-pet-sitter'),
    path('PetSitter/delete/', DeletePetSitterAPIView.as_view(), name='delete-pet-sitter'),
    path('PetSitter/fetchAll/', FetchAllPetSitterListAPIView.as_view(), name='fetchAll-pet-sitters'),
    path('PetSitter/switch/', SwitchPetSitterStatusesAPIView.as_view(), name='switch-pet-sitter'),
]