from django.urls import path
from DynamicPets.views import (CreateDynamicPetTypeAPI, UpdateDynamicPetTypeAPI, DeleteDynamicPetTypeAPI, FetchAllDynamicPetTypesAPI)
from DynamicPets.Breeds.views import (CreateDynamicPetBreedAPI, UpdateDynamicPetBreedAPI, DeleteDynamicPetBreedAPI, FetchAllDynamicPetBreedsAPI, FetchBreedsByPetTypeAPI)

urlpatterns = [
    path('type/create/', CreateDynamicPetTypeAPI.as_view(), name='dynamic_petType-create'),
    path('type/update/', UpdateDynamicPetTypeAPI.as_view(), name='dynamic_petType-update'),
    path('type/delete/', DeleteDynamicPetTypeAPI.as_view(), name='dynamic_petType-delete'),
    path('type/fetchAll/', FetchAllDynamicPetTypesAPI.as_view(), name='dynamic_petTye-fetchAll'),
    
    path('breed/create/', CreateDynamicPetBreedAPI.as_view(), name='dynamic_petType-create'),
    path('breed/update/', UpdateDynamicPetBreedAPI.as_view(), name='dynamic_petType-update'),
    path('breed/delete/', DeleteDynamicPetBreedAPI.as_view(), name='dynamic_petType-delete'),
    path('breed/fetchAll/', FetchAllDynamicPetBreedsAPI.as_view(), name='dynamic_petTye-fetchAll'),
    path('breed/fetchByType/', FetchBreedsByPetTypeAPI.as_view(), name='dynamic_petTye-fetchByType'),
]