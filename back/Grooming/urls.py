from django.urls import path
from Grooming.Service_list.views import (AddGroomingServiceAPIView, UpdateGroomingServiceAPIView,
                                         DeleteGroomingServiceAPIView, FetchAllGroomingServicesAPIView,
                                         FetchGroomingServiceByIdAPIView, SwitchGroomingServiceStatusAPIView,
                                         UpdateGroomingServiceStaffAPIView)
# from Grooming.subcategory_list.views import (AddGroomingSubCategoryAPIView, UpdateGroomingSubCategoryListAPIView,
#                                              DeleteGroomingSubCategoryAPIView, FetchAllGroomingSubCategoryListAPIView,
#                                              FetchGroomingSubcategoriesByCategoryIdAPIView,
#                                              FilterGroomingAllSubCategoriesAPIView)
from Grooming.Groomer_list.views import (AddNewGroomerAPIView, UpdateGroomerAPIView, FetchGroomerByIdAPIView,
                                         DeleteGroomerAPIView, FetchAllGroomerListAPIView, SwitchGroomerStatusesAPIView)
from Grooming.Grooming_Bookings.views import (CreateGroomingBookingAPIView, UpdateGroomingBookingAPIView,
                                              DeleteGroomingBookingAPIView, FetchAllGroomingBookingsAPIView,
                                              RetrieveGroomingBookingAPIView, SwitchGroomingBookingStatusAPIView)
from Grooming.category.views import (AddGroomingCategoryAPIView, UpdateGroomingCategoryAPIView,
                                     DeleteGroomingCategoryAPIView, FetchAllGroomingCategories,
                                     SwitchGroomingCategoryStatusAPIView)

"""
path('api/auth/Service/etc..,,..')
"""

urlpatterns = [
    path('Groomer/add/', AddNewGroomerAPIView.as_view(), name='add-new-groomer'),
    path('Groomer/update/', UpdateGroomerAPIView.as_view(), name='update-groomer'),
    path('Groomer/delete/', DeleteGroomerAPIView.as_view(), name='delete-groomer'),
    path('Groomer/fetchAll/', FetchAllGroomerListAPIView.as_view(), name='fetch-all-groomers'),
    path('Groomer/fetchById/', FetchGroomerByIdAPIView.as_view(), name='fetch-by-id-groomer'),
    path('Groomer/switch/', SwitchGroomerStatusesAPIView.as_view(), name='switch-satus-groomer'),

    path('Grooming/Category/add/', AddGroomingCategoryAPIView.as_view(), name='add-new-category'),
    path('Grooming/Category/update/', UpdateGroomingCategoryAPIView.as_view(), name='update-category'),
    path('Grooming/Category/delete/', DeleteGroomingCategoryAPIView.as_view(), name='delete-category'),
    path('Grooming/Category/fetchAll/', FetchAllGroomingCategories.as_view(), name='fetch-all-categories'),
    # path('Grooming/Category/fetchById/', FetchCategoriesByServiceAPIView.as_view(),
    #      name='fetch-by-id-category'),
    path('Grooming/Category/switch/', SwitchGroomingCategoryStatusAPIView.as_view(), name='switch-satus-categories'),
    # path('Grooming/Category/filter/', FilterGroomingAllSubCategoriesAPIView.as_view(), name='filter-categories'),

#     path('Grooming/subcategory/add/', AddGroomingSubCategoryAPIView.as_view(), name='add-new-category'),
#     path('Grooming/subcategory/update/', UpdateGroomingSubCategoryListAPIView.as_view(), name='update-category'),
#     path('Grooming/subcategory/delete/', DeleteGroomingSubCategoryAPIView.as_view(), name='delete-category'),
#     path('Grooming/subcategory/fetchAll/', FetchAllGroomingSubCategoryListAPIView.as_view(),
#          name='fetch-all-categories'),
#     path('Grooming/subcategory/fetchById/', FetchGroomingSubcategoriesByCategoryIdAPIView.as_view(),
#          name='fetch-by-id-subcategory'),
#     # path('Grooming/subcategory/switch/', SwitchGroomingSubCategoryStatusAPIView.as_view(), name='switch-satus-categories'),
#     path('Grooming/subcategory/filter/', FilterGroomingAllSubCategoriesAPIView.as_view(), name='filter-categories'),

    path('Grooming/service/add/', AddGroomingServiceAPIView.as_view(), name='add-new-service'),
    path('Grooming/service/update/', UpdateGroomingServiceAPIView.as_view(), name='update-service'),
    path('Grooming/service/delete/', DeleteGroomingServiceAPIView.as_view(), name='delete-service'),
    path('Grooming/service/fetchAll/', FetchAllGroomingServicesAPIView.as_view(), name='fetch-all-services'),
    path('Grooming/service/fetchById/', FetchGroomingServiceByIdAPIView.as_view(), name='fetch-by-id-service'),
    path('Grooming/service/switch/', SwitchGroomingServiceStatusAPIView.as_view(), name='switch-satus-service'),
    path('Grooming/service/updateStaff/', UpdateGroomingServiceStaffAPIView.as_view(), name='update-staff-service'),

    path('Grooming/Booking/add/', CreateGroomingBookingAPIView.as_view(), name='add-new-service'),
    path('Grooming/Booking/update/', UpdateGroomingBookingAPIView.as_view(), name='update-service'),
    path('Grooming/Booking/delete/', DeleteGroomingBookingAPIView.as_view(), name='delete-service'),
    path('Grooming/Booking/fetchAll/', FetchAllGroomingBookingsAPIView.as_view(), name='fetch-all-services'),
    path('Grooming/Booking/fetchById/', RetrieveGroomingBookingAPIView.as_view(), name='fetch-by-id-service'),
    path('Grooming/Booking/switch/', SwitchGroomingBookingStatusAPIView.as_view(), name='switch-Grooming-status'),
]
