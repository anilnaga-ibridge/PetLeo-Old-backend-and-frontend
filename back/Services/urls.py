from django.urls import path

from Services.views import (CreateDynamicServiceAPI, UpdateDynamicServiceAPI, FetchAllDynamicServices, DeleteServiceByIdAPI,
                            SwitchServicetatusesAPIView)
from Services.ChildServices.views import (CreateChildServiceAPIView, DeleteChildServiceByIdAPI, FetchAllDynamicChildServices, 
                                          UpdateDynamicChildServiceAPI, SwitchChildServicetatusesAPIView, FetchChildServicesByService)

urlpatterns = [
    path('create/', CreateDynamicServiceAPI.as_view(), name='create-service'),
    path('update/', UpdateDynamicServiceAPI.as_view(), name='update-service'),
    path('fetchAll/', FetchAllDynamicServices.as_view(), name='update-service'),
    path('delete/', DeleteServiceByIdAPI.as_view(), name='update-service'),
    path('switch/', SwitchServicetatusesAPIView.as_view(), name='switch-status'),
    # path('testFetchAll/', FetchAllDynamicServicesTest.as_view(), name='fetch-all'),
    
    path('child/create/', CreateChildServiceAPIView.as_view(), name='create-child-service'),
    path('child/update/', UpdateDynamicChildServiceAPI.as_view(), name='update-child-service'),
    path('child/fetchAll/', FetchAllDynamicChildServices.as_view(), name='fetchAll-child-services'),
    path('child/delete/', DeleteChildServiceByIdAPI.as_view(), name='delete-child-service'),
    path('child/switch/', SwitchChildServicetatusesAPIView.as_view(), name='switch-status'),
    path('child/fetchByService/', FetchChildServicesByService.as_view(), name='fetch-by-service'),
]