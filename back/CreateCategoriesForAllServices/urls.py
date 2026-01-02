from django.urls import path
from CreateCategoriesForAllServices.views import (AddCategoryAPIView, UpdateCategoryAPIView, DeleteCategoryAPIView,
                                                  SwitchCategoryStatusAPIView, FetchAllCategoriesWithServicesAPIView,
                                                  FetchCategoriesByServiceAPIView, FilterAllCategoriesAPIView)

"""
path('api/auth/CategoriesForServices/'), etc...
"""


urlpatterns = [
    path('services/create/categories/', AddCategoryAPIView.as_view(), name='create-categories'),
    path('services/fetchAll/categories/', FetchAllCategoriesWithServicesAPIView.as_view(), name='fetchAll-categories'),
    path('services/update/categories/', UpdateCategoryAPIView.as_view(), name='update-categories'),
    path('services/delete/categories/', DeleteCategoryAPIView.as_view(), name='delete-categories'),
    path('services/switch/categories/', SwitchCategoryStatusAPIView.as_view(), name='switch-status-categories'),
    path('services/fetchCategories/byServices/', FetchCategoriesByServiceAPIView.as_view(),
         name='service-Name-categories'),
    path('services/filter/categories/', FilterAllCategoriesAPIView.as_view(), name='service-Name-categories'),
]