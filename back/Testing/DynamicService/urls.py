from django.urls import path

from .views import CreateDynamicServiceAPI, UpdateDynamicServiceAPI, FetchAllDynamicServices, DeleteServiceByIdAPI
from DynamicService.ChildServices.views import CreateChildServiceAPIView, DeleteChildServiceByIdAPI, FetchAllDynamicChildServices, UpdateDynamicChildServiceAPI

urlpatterns = [
    path('create/', CreateDynamicServiceAPI.as_view(), name='create-service'),
    path('update/', UpdateDynamicServiceAPI.as_view(), name='update-service'),
    path('fetchAll/', FetchAllDynamicServices.as_view(), name='update-service'),
    path('delete/', DeleteServiceByIdAPI.as_view(), name='update-service'),
    
    path('child/create/', CreateChildServiceAPIView.as_view(), name='create-child-service'),
    path('child/update/', UpdateDynamicChildServiceAPI.as_view(), name='update-child-service'),
    path('child/fetchAll/', FetchAllDynamicChildServices.as_view(), name='update-child-service'),
    path('child/delete/', DeleteChildServiceByIdAPI.as_view(), name='update-child-service'),
]