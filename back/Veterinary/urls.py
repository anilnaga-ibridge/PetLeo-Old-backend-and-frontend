from django.urls import path

from Boarding.Boarding_bookings.views import RetrieveBoardingBookingAPIView
from Veterinary.category.views import AddCategoryAPIView, UpdateCategoryAPIView, DeleteCategoryAPIView, \
    FetchAllCategories, SwitchCategoryStatusAPIView, FetchCategoriesByServiceAPIView
from Veterinary.sub_category.views import AddNewVetSubCategoryListAPIView, UpdateNewSubCategoryListAPIView, \
    DeleteVeterinarySubCategoryAPIView, FetchAllNewSubCategoryListAPIView, SwitchVeterinaryCategoryStatusAPIView, \
    FilterAllSubCategoriesAPIView, FetchSubcategoriesByCategoryIdAPIView
from Veterinary.service_list.views import AddVetServiceAPIView, UpdateVetServiceAPIView, \
    FetchAllVetServiceFacilityListAPIView, DeleteVetServiceAPIView, SwitchVetServiceStatusAPIView, \
    UpdateVeterinaryServiceStaffAPIView
from Veterinary.veterinarian_list.views import AddNewVeterinarianAPIView, UpdateVeterinarianAPIView, \
    DeleteVeterinarianAPIView, FetchAllVeterinarianListAPIView, FetchVeterinarianByIdAPIView, \
    SwitchVeterinarianStatusesAPIView
from Veterinary.veterinary_bookings.views import CreateVeterinaryBookingAPIView, UpdateVeterinaryBookingAPIView, \
    FetchAllVeterinaryBookingsAPIView, DeleteVeterinaryBookingAPIView, SwitchVetBookingStatusAPIView
# from Veterinary.SetPassword.views import VeterinarianSetPasswordAPIView
# from Veterinary.Login.views import VeterinarianLoginAPIView
# from Veterinary.SignUp.views import VeterinarianSignupAPIView
# from Veterinary.veterinarian_list.login.views import VeterinarianLoginAPIView

"""
path('api/auth/Service/etc..,,..')
"""

urlpatterns = [
    path('Veterinarian/add/', AddNewVeterinarianAPIView.as_view(), name='add-new-veterinarian'),
    path('Veterinarian/update/', UpdateVeterinarianAPIView.as_view(), name='update-veterinarian'),
    path('Veterinarian/delete/', DeleteVeterinarianAPIView.as_view(), name='delete-veterinarian'),
    path('Veterinarian/fetchAll/', FetchAllVeterinarianListAPIView.as_view(),
         name='fetch-all-veterinarian'),
    path('Veterinarian/fetchById/', FetchVeterinarianByIdAPIView.as_view(),
         name='fetchById-veterinarian'),
    path('Veterinarian/switch/', SwitchVeterinarianStatusesAPIView.as_view(), name='switch-status-veterinarian'),
    
    # path('Veterinarian/signup/', VeterinarianSignupAPIView.as_view(), name='vet-signup'),
    # path('Veterinarian/set-password/', VeterinarianSetPasswordAPIView.as_view(), name='set-account-password'),
    # path('Veterinarian/login/', VeterinarianLoginAPIView.as_view(), name='vet-login'), 

    path('Veterinary/Category/add/', AddCategoryAPIView.as_view(), name='add-new-category'),
    path('Veterinary/Category/update/', UpdateCategoryAPIView.as_view(), name='update-category'),
    path('Veterinary/Category/delete/', DeleteCategoryAPIView.as_view(), name='delete-category'),
    path('Veterinary/Category/fetchAll/', FetchAllCategories.as_view(), name='fetch-all-categories'),
    path('Veterinary/Category/switch/', SwitchCategoryStatusAPIView.as_view(),
         name='switch-satus-categories'),
    # path('Veterinary/Category/filter/', FilterAllSubCategoriesAPIView.as_view(), name='switch-satus-categories'),
    path('Veterinary/Category/byCategoryId/', FetchCategoriesByServiceAPIView.as_view(),
         name='fetch-sub-categories-by-category'),

    # path('Veterinary/subcategory/add/', AddNewVetSubCategoryListAPIView.as_view(), name='add-new-subcategory'),
    # path('Veterinary/subcategory/update/', UpdateNewSubCategoryListAPIView.as_view(), name='update-subcategory'),
    # path('Veterinary/subcategory/delete/', DeleteVeterinarySubCategoryAPIView.as_view(), name='delete-subcategory'),
    # path('Veterinary/subcategory/fetchAll/', FetchAllNewSubCategoryListAPIView.as_view(), name='fetch-all-subcategories'),
    # path('Veterinary/subcategory/switch/', SwitchVeterinaryCategoryStatusAPIView.as_view(),
    #      name='switch-satus-categories'),
    # path('Veterinary/subcategory/filter/', FilterAllSubCategoriesAPIView.as_view(), name='switch-satus-subcategory'),
    # path('Veterinary/subcategory/byCategoryId/', FetchSubcategoriesByCategoryIdAPIView.as_view(),
    #      name='fetch-sub-categories-by-category'),

    path('Veterinary/service/add/', AddVetServiceAPIView.as_view(), name='add-service'),
    path('Veterinary/service/update/', UpdateVetServiceAPIView.as_view(), name='update-service'),
    path('Veterinary/service/fetchAll/', FetchAllVetServiceFacilityListAPIView.as_view(), name='fetchAll-service'),
    # path('Vet/service/fetchById/', FetchVeterinaryServiceByIdAPIView.as_view(), name='fetchByid-service'),
    path('Veterinary/service/delete/', DeleteVetServiceAPIView.as_view(), name='delete-service'),
    path('Veterinary/service/switch/', SwitchVetServiceStatusAPIView.as_view(), name='switch-Vet-status-service'),
    path('Veterinary/service/updateStaff/', UpdateVeterinaryServiceStaffAPIView.as_view(), name='update-staff-service'),

    path('Veterinary/Booking/add/', CreateVeterinaryBookingAPIView.as_view(), name='add-veterinary-booking'),
    path('Veterinary/Booking/update/', UpdateVeterinaryBookingAPIView.as_view(), name='update-veterinary-booking'),
    path('Veterinary/Booking/fetchAll/', FetchAllVeterinaryBookingsAPIView.as_view(), name='list-veterinary-booking'),
    path('Veterinary/Booking/delete/', DeleteVeterinaryBookingAPIView.as_view(), name='delete-veterinary-booking'),
    path('Veterinary/Booking/fetchById/', RetrieveBoardingBookingAPIView.as_view(), name='retrieve-veterinary-booking'),
    path('Veterinary/Booking/switch/', SwitchVetBookingStatusAPIView.as_view(), name='switch-veterinary-status'),
]