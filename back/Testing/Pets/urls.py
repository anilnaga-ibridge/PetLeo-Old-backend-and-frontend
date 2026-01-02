from django.urls import path
from .views import (CreateDynamicPetTypeAPI, FetchAllDynamicPetTypesAPI)

urlpatterns = [
    path('type/create/', CreateDynamicPetTypeAPI.as_view(), name='dynamic_petType-create'),
     path('type/fetchAll/', FetchAllDynamicPetTypesAPI.as_view(), name='dynamic_petTye-fetchAll'),
]