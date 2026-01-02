from django.urls import path
from . import views
from .subuser.views import (AddNewSubuser, UpdateSubuser, DeleteSubuser, GetAllSubuser, FetchSubuserByID,
                            FilterAllSubUsersAPIView)

from .businessOverview.views import BusinessOverviewAPIView
from .businessDetails.views import BusinessDetailsAPIView
from .documentsVerification.views import DocumentVerificationAPIView
from .newLogin.views import RegisterAPIView, FetchMainUserByID, UpdateMainUserAPIView
from .newLogin.loginViews import LoginAPIView
from .fetchAllUsers.views import FilterAllUsersAPIView
from .sendEmail.views import SendVerifyEmailServiceProviderAPIView
from .verify_otp.views import VerifyServiceProviderAPIView
from .forgot_password.views import ForgotPasswordAPIView
from .reset_password.views import ResetPasswordAPIView
from MainApp.test.uploadMedia.views import MediaUploadView
from MainApp.test.AfterLaunch.views import AfterLaunchAPIView
# from MainApp.test.businessInfo.views import ServiceProviderUpdateBusinessInfo
from .setUserAccountPassword.views import SetPasswordView
from .resend_otp.views import ResendOtpAPIView
from .superAdmin.views import SuperAdminLoginAPIView, DeleteUserBySuperAdminAPIView
from .createPassword.views import CreatePasswordThroughLink
from .subuser.login.views import SubuserLoginAPIView

from MainApp.Services.Boarding.Service_facility.views import (AddServiceFacilityAPIView, UpdateServiceFacilityAPIView,
                                                              DeleteServiceFacilityAPIView,
                                                              FetchAllServiceFacilitiesAPIView,
                                                              FetchServiceFacilityByIdAPIView, SwitchStatusAPIView)

from MainApp.Services.Boarding.Boarder_list.views import (AddNewBoarderAPIView, UpdateBoarderAPIView,
                                                          DeleteBoarderAPIView, SwitchBoarderStatusesAPIView,
                                                          FetchBoarderByIdAPIView, FetchAllBoarderListAPIView)

from .Customers.views import (CustomerCreateAPIView, UpdateCustomerAPIView, DeleteCustomerAPIView,
                              FetchAllCustomerListAPIView, FetchCustomerByIdAPIView, SwitchStatusesAPIView)
from .Customers.pets.views import (CreatePetAPIView, UpdatePetAPIView, DeletePetAPIView, ListPetsByOwnerAPIView)
from MainApp.Services.Boarding.Boarding_bookings.views import (CreateBoardingBookingAPIView,
                                                               DeleteBoardingBookingAPIView,
                                                               UpdateBoardingBookingAPIView,
                                                               ListBoardingBookingsAPIView,
                                                               RetrieveBoardingBookingAPIView,
                                                               SwitchBoardingBookingStatusAPIView)
from MainApp.Services.Veterinary.veterinarian_list.views import (DeleteVeterinarianAPIView, UpdateVeterinarianAPIView,
                                                                 SwitchVeterinarianStatusesAPIView,
                                                                 FetchVeterinarianByIdAPIView,
                                                                 AddNewVeterinarianAPIView,
                                                                 FetchAllVeterinarianListAPIView)
# VeterinaryServiceChoicesAPIView,
# VeterinaryCategoryChoicesAPIView)
from MainApp.Services.Veterinary.category_list.views import (SwitchVeterinaryCategoryStatusAPIView,
                                                             AddNewVetSubCategoryListAPIView,
                                                             UpdateNewSubCategoryListAPIView,
                                                             FetchAllNewSubCategoryListAPIView,
                                                             DeleteVeterinarySubCategoryAPIView,
                                                             FilterAllSubCategoriesAPIView,
                                                             FetchSubcategoriesByCategoryIdAPIView)
from MainApp.Services.Veterinary.service_list.views import (AddVetServiceAPIView, UpdateVetServiceAPIView,
                                                            DeleteVetServiceAPIView,
                                                            FetchAllVetServiceFacilityListAPIView,
                                                            SwitchVetServiceStatusAPIView,
                                                            UpdateVeterinaryServiceStaffAPIView)
from MainApp.Services.Veterinary.veterinary_bookings.views import (CreateVeterinaryBookingAPIView,
                                                                   UpdateVeterinaryBookingAPIView,
                                                                   FetchAllVeterinaryBookingsAPIView,
                                                                   DeleteVeterinaryBookingAPIView,
                                                                   RetrieveVeterinaryBookingAPIView,
                                                                   SwitchVetBookingStatusAPIView)

from MainApp.Services.Grooming.Groomer_list.views import (AddNewGroomerAPIView, UpdateGroomerAPIView,
                                                          FetchGroomerByIdAPIView, DeleteGroomerAPIView,
                                                          FetchAllGroomerListAPIView, SwitchGroomerStatusesAPIView)

from MainApp.Services.Grooming.Category_list.views import (AddGroomingSubCategoryAPIView,
                                                           UpdateGroomingSubCategoryListAPIView,
                                                           DeleteGroomingSubCategoryAPIView,
                                                           FetchAllGroomingSubCategoryListAPIView,
                                                           FetchGroomingSubcategoriesByCategoryIdAPIView,
                                                           SwitchGroomingCategoryStatusAPIView,
                                                           FilterGroomingAllSubCategoriesAPIView)

from MainApp.Services.Grooming.Service_list.views import (AddGroomingServiceAPIView, UpdateGroomingServiceAPIView,
                                                          DeleteGroomingServiceAPIView, FetchAllGroomingServicesAPIView,
                                                          FetchGroomingServiceByIdAPIView,
                                                          SwitchGroomingServiceStatusAPIView,
                                                          UpdateGroomingServiceStaffAPIView)

from MainApp.Services.Grooming.Grooming_Bookings.views import (CreateGroomingBookingAPIView,
                                                               UpdateGroomingBookingAPIView,
                                                               DeleteGroomingBookingAPIView,
                                                               FetchAllGroomingBookingsAPIView,
                                                               RetrieveGroomingBookingAPIView, SwitchGroomingBookingStatusAPIView)
from MainApp.Services.services.views import ServicesForChoicesAPIView
from MainApp.Services.CreateCategoriesForAllServices.views import (AddCategoryAPIView, UpdateCategoryAPIView,
                                                                   DeleteCategoryAPIView, SwitchCategoryStatusAPIView,
                                                                   FetchAllCategoriesWithServicesAPIView,
                                                                   FetchCategoriesByServiceAPIView,
                                                                   FilterAllCategoriesAPIView)
from MainApp.Services.Training.Trainer_list.views import (AddNewTrainerAPIView, UpdateTrainerAPIView,
                                                          DeleteTrainerAPIView, FetchAllTrainerListAPIView,
                                                          FetchTrainerByIdAPIView, SwitchTrainerStatusesAPIView)

from MainApp.Services.Training.ServiceFacility_list.views import (AddTrainingServiceAPIView,
                                                                  UpdateTrainingServiceAPIView,
                                                                  DeleteTrainingServiceAPIView,
                                                                  FetchAllTrainingServicesAPIView,
                                                                  FetchTrainingServiceByIdAPIView,
                                                                  SwitchTrainingServiceStatusAPIView,
                                                                  UpdateServiceDurationAPIView)

from MainApp.Services.Training.TrainingBookings_list.views import (CreateTrainingBookingAPIView,
                                                                   UpdateTrainingBookingAPIView,
                                                                   DeleteTrainingBookingAPIView,
                                                                   FetchAllTrainingBookingsAPIView,
                                                                   SwitchTrainingBookingStatusAPIView)
from MainApp.Services.Walking.duration.views import (AddWalkingDurationAPIView, UpdateWalkingDurationAPIView,
                                                     DeleteWalkingDurationAPIView, FetchAllWalkingDurationsAPIView,
                                                     SwitchWalkingDurationStatusAPIView)
from MainApp.Services.Walking.walker.views import (AddNewWalkerAPIView, UpdateWalkerAPIView,
                                                   DeleteWalkerAPIView, FetchAllWalkerListAPIView,
                                                   FetchWalkerByIdAPIView,
                                                   SwitchWalkerStatusesAPIView)
from MainApp.Services.Walking.walking_bookings.views import (CreateWalkingBookingAPIView, UpdateWalkingBookingAPIView,
                                                             DeleteWalkingBookingAPIView, FetchAllWalkingBookingsAPIView,
                                                             SwitchWalkingBookingStatusAPIView)

from MainApp.Services.Daycare.dayCareTaker.views import (AddNewDaycareTakerAPIView, UpdateDaycareTakerAPIView,
                                                         DeleteDaycareTakerAPIView, FetchAllDaycareTakerListAPIView,
                                                         FetchDaycareTakerByIdAPIView, SwitchDaycareTakerStatusesAPIView)
from MainApp.Services.Daycare.dayCareBookings.views import (CreateDayCareBookingsAPIView, UpdateDayCareBookingsAPIView,
                                                            DeleteDayCareBookingsAPIView, FetchAllDayCareBookingsAPIView,
                                                            SwitchDayCareBookingsStatusAPIView)
from MainApp.Services.PetSitterList.views import (AddNewPetSitterAPIView, UpdatePetSitterAPIView, DeletePetSitterAPIView,
                                                  FetchPetSitterByIdAPIView, FetchAllPetSitterListAPIView,
                                                  SwitchPetSitterStatusesAPIView)

from MainApp.Services.PetStoreList.views import (AddNewPetStoreAPIView,UpdatePetStoreAPIView,DeletePetStoreAPIView,
                                                 FetchPetStoreByIdAPIView,FetchAllPetStoreListAPIView,
                                                 SwitchPetStoreStatusesAPIView)


urlpatterns = [
    path('no_permission/', views.no_permission, name='no_permission'),
    # path('fetchAllServices/', FetchAllServices.as_view(), name='fetch-all-services'),
    path('afterLaunch/', AfterLaunchAPIView.as_view(), name="after-launch"),

    # path('allUsers/', ListUsersAPIView.as_view(), name="all-users"),
    # path('filteredUsers/', UserListView.as_view(), name="filtered-users"),
    path('filterAllUsers/', FilterAllUsersAPIView.as_view(), name="filtered-users"),
    path('superAdminLogin/', SuperAdminLoginAPIView.as_view(), name="superAdmin-Login"),
    path('deleteUser/', DeleteUserBySuperAdminAPIView.as_view(), name="delete-user"),
    path('register/', RegisterAPIView.as_view(), name='new-register'),
    path('Login/', LoginAPIView.as_view(), name='new-Login'),
    path('verifyOTP/', VerifyServiceProviderAPIView.as_view(), name='verify-otp'),
    path('verifyEmail/', SendVerifyEmailServiceProviderAPIView.as_view(), name='verify-otp'),
    path('updateBusinessOverview/', BusinessOverviewAPIView.as_view(), name='update-business-overview'),
    path('updateBusinessDetails/', BusinessDetailsAPIView.as_view(), name='update-business-details'),
    path('updateDocumentVerification/', DocumentVerificationAPIView.as_view(), name='update-document-verify'),
    path('forgotPassword/', ForgotPasswordAPIView.as_view(), name='forgot-password'),
    path('resetPassword/', ResetPasswordAPIView.as_view(), name='reset-password'),
    path('uploadMedia/', MediaUploadView.as_view(), name='upload-media'),
    # path('updateBusinessInfo/', ServiceProviderUpdateBusinessInfo.as_view(), name="update-business-info"),
    path('setAccountPassword/', SetPasswordView.as_view(), name="set-account-password"),
    path('resendOTP/', ResendOtpAPIView.as_view(), name="resend-otp"),
    path('fetchMainUser/', FetchMainUserByID.as_view(), name="fetch-user-by-id"),
    path('updateMainUser/', UpdateMainUserAPIView.as_view(), name="update-user"),

    path('addSubuser/', AddNewSubuser.as_view(), name='add-new-subuser'),
    path('createPassword/', CreatePasswordThroughLink.as_view(), name='create-password'),
    path('subuserLogin/', SubuserLoginAPIView.as_view(), name='Login-subuser'),
    path('updateSubuser/', UpdateSubuser.as_view(), name='update-subuser'),
    path('deleteSubuser/', DeleteSubuser.as_view(), name='delete-subuser'),
    path('getAllSubuser/', GetAllSubuser.as_view(), name='get_all_subuser'),
    path('fetchSubuserbyMainUserId/', FilterAllSubUsersAPIView.as_view(), name='get_subuser'),
    path('getSubuser/', FetchSubuserByID.as_view(), name='fetch-subuser'),
    path('filterSubusers/', FilterAllSubUsersAPIView.as_view(), name='filter-subuser'),

    path('customer/createCustomer/', CustomerCreateAPIView.as_view(), name='create-customer'),
    path('customer/updateCustomer/', UpdateCustomerAPIView.as_view(), name='update-customer'),
    path('customer/deleteCustomer/', DeleteCustomerAPIView.as_view(), name='delete-customer'),
    path('customer/fetchAll/', FetchAllCustomerListAPIView.as_view(), name='fetchAll-customer'),
    path('customer/fetchById/', FetchCustomerByIdAPIView.as_view(), name='fetchById-customer'),
    path('customer/switch/', SwitchStatusesAPIView.as_view(), name='switch-status-customer'),

    path('pet/createPet/', CreatePetAPIView.as_view(), name='create-pet'),
    path('pet/updatePet/', UpdatePetAPIView.as_view(), name='update-pet'),
    path('pet/deletePet/', DeletePetAPIView.as_view(), name='delete-customer'),
    path('pet/fetchAll/', ListPetsByOwnerAPIView.as_view(), name='fetchAll-customer'),

    path('serviceFacility/add/', AddServiceFacilityAPIView.as_view(), name='create-service-facility'),
    path('serviceFacility/update/', UpdateServiceFacilityAPIView.as_view(), name='update-service-facility'),
    path('serviceFacility/delete/', DeleteServiceFacilityAPIView.as_view(), name='delete-service-facility'),
    path('serviceFacility/fetchAll/', FetchAllServiceFacilitiesAPIView.as_view(), name='fetch-all-service-facility'),
    path('serviceFacility/fetchById/', FetchServiceFacilityByIdAPIView.as_view(), name='fetch-service-facility'),
    path('serviceFacility/switchStatus/', SwitchStatusAPIView.as_view(), name='updateStatus-service-facility'),

    path('BoarderList/add/', AddNewBoarderAPIView.as_view(), name='add-new-boarder'),
    path('BoarderList/update/', UpdateBoarderAPIView.as_view(), name='update-boarder'),
    path('BoarderList/delete/', DeleteBoarderAPIView.as_view(), name='update-boarder'),
    path('BoarderList/fetchAll/', FetchAllBoarderListAPIView.as_view(), name='update-boarder'),
    path('BoarderList/fetchById/', FetchBoarderByIdAPIView.as_view(), name='update-boarder'),
    path('BoarderList/switchStatuses/', SwitchBoarderStatusesAPIView.as_view(), name='switch-boarder'),

    path('BoardingBooking/add/', CreateBoardingBookingAPIView.as_view(), name='add-new-boarding-booking'),
    path('BoardingBooking/update/', UpdateBoardingBookingAPIView.as_view(), name='update-boarding-booking'),
    path('BoardingBooking/delete/', DeleteBoardingBookingAPIView.as_view(), name='delete-boarding-booking'),
    path('BoardingBooking/fetchAll/', ListBoardingBookingsAPIView.as_view(), name='fetchAll-boarding-booking'),
    path('BoardingBooking/fetchById/', RetrieveBoardingBookingAPIView.as_view(), name='fetchByID-boarding-booking'),
    path('BoardingBooking/switch/', SwitchBoardingBookingStatusAPIView.as_view(), name='switch-boarding-booking-status'),

    path('Veterinarian/add/', AddNewVeterinarianAPIView.as_view(), name='add-new-veterinarian'),
    path('Veterinarian/update/', UpdateVeterinarianAPIView.as_view(), name='update-veterinarian'),
    path('Veterinarian/delete/', DeleteVeterinarianAPIView.as_view(), name='delete-veterinarian'),
    path('Veterinarian/fetchAll/', FetchAllVeterinarianListAPIView.as_view(),
         name='fetch-all-veterinarian'),
    path('Veterinarian/fetchById/', FetchVeterinarianByIdAPIView.as_view(),
         name='fetchById-veterinarian'),
    path('Veterinarian/switch/', SwitchVeterinarianStatusesAPIView.as_view(), name='switch-status-veterinarian'),
    # path('Veterinarian/serviceChoices/', VeterinaryServiceChoicesAPIView.as_view(), name='service-choices-data'),
    # path('Veterinarian/categoryChoices/', VeterinaryCategoryChoicesAPIView.as_view(), name='category-choices-data'),

    path('Veterinary/category/add/', AddNewVetSubCategoryListAPIView.as_view(), name='add-new-category'),
    path('Veterinary/category/update/', UpdateNewSubCategoryListAPIView.as_view(), name='update-category'),
    path('Veterinary/category/delete/', DeleteVeterinarySubCategoryAPIView.as_view(), name='delete-category'),
    path('Veterinary/category/fetchAll/', FetchAllNewSubCategoryListAPIView.as_view(), name='fetch-all-categories'),
    path('Veterinary/category/switch/', SwitchVeterinaryCategoryStatusAPIView.as_view(),
         name='switch-satus-categories'),
    path('Veterinary/category/filter/', FilterAllSubCategoriesAPIView.as_view(), name='switch-satus-categories'),
    path('Veterinary/subcategory/byCategoryId/', FetchSubcategoriesByCategoryIdAPIView.as_view(),
         name='fetch-sub-categories-by-category'),

    path('Vet/service/add/', AddVetServiceAPIView.as_view(), name='add-service'),
    path('Vet/service/update/', UpdateVetServiceAPIView.as_view(), name='update-service'),
    path('Vet/service/fetchAll/', FetchAllVetServiceFacilityListAPIView.as_view(), name='fetchAll-service'),
    # path('Vet/service/fetchById/', FetchVeterinaryServiceByIdAPIView.as_view(), name='fetchByid-service'),
    path('Vet/service/delete/', DeleteVetServiceAPIView.as_view(), name='delete-service'),
    path('Vet/service/switch/', SwitchVetServiceStatusAPIView.as_view(), name='switch-Vet-status-service'),
    path('Vet/service/updateStaff/', UpdateVeterinaryServiceStaffAPIView.as_view(), name='update-staff-service'),

    path('Veterinary/Booking/add/', CreateVeterinaryBookingAPIView.as_view(), name='add-veterinary-booking'),
    path('Veterinary/Booking/update/', UpdateVeterinaryBookingAPIView.as_view(), name='update-veterinary-booking'),
    path('Veterinary/Booking/fetchAll/', FetchAllVeterinaryBookingsAPIView.as_view(), name='list-veterinary-booking'),
    path('Veterinary/Booking/delete/', DeleteVeterinaryBookingAPIView.as_view(), name='delete-veterinary-booking'),
    path('Veterinary/Booking/fetchById/', RetrieveBoardingBookingAPIView.as_view(), name='retrieve-veterinary-booking'),
    path('Veterinary/Booking/switch/', SwitchVetBookingStatusAPIView.as_view(), name='switch-veterinary-status'),

    path('Groomer/add/', AddNewGroomerAPIView.as_view(), name='add-new-groomer'),
    path('Groomer/update/', UpdateGroomerAPIView.as_view(), name='update-groomer'),
    path('Groomer/delete/', DeleteGroomerAPIView.as_view(), name='delete-groomer'),
    path('Groomer/fetchAll/', FetchAllGroomerListAPIView.as_view(), name='fetch-all-groomers'),
    path('Groomer/fetchById/', FetchGroomerByIdAPIView.as_view(), name='fetch-by-id-groomer'),
    path('Groomer/switch/', SwitchGroomerStatusesAPIView.as_view(), name='switch-satus-groomer'),

    path('Grooming/category/add/', AddGroomingSubCategoryAPIView.as_view(), name='add-new-category'),
    path('Grooming/category/update/', UpdateGroomingSubCategoryListAPIView.as_view(), name='update-category'),
    path('Grooming/category/delete/', DeleteGroomingSubCategoryAPIView.as_view(), name='delete-category'),
    path('Grooming/category/fetchAll/', FetchAllGroomingSubCategoryListAPIView.as_view(), name='fetch-all-categories'),
    path('Grooming/category/fetchById/', FetchGroomingSubcategoriesByCategoryIdAPIView.as_view(),
         name='fetch-by-id-category'),
    path('Grooming/category/switch/', SwitchGroomingCategoryStatusAPIView.as_view(), name='switch-satus-categories'),
    path('Grooming/category/filter/', FilterGroomingAllSubCategoriesAPIView.as_view(), name='filter-categories'),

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

    path('services/forDropdown/', ServicesForChoicesAPIView.as_view(), name='fetch-services-for-dropdown'),
    path('services/create/categories/', AddCategoryAPIView.as_view(), name='create-categories'),
    path('services/fetchAll/categories/', FetchAllCategoriesWithServicesAPIView.as_view(), name='fetchAll-categories'),
    path('services/update/categories/', UpdateCategoryAPIView.as_view(), name='update-categories'),
    path('services/delete/categories/', DeleteCategoryAPIView.as_view(), name='delete-categories'),
    path('services/switch/categories/', SwitchCategoryStatusAPIView.as_view(), name='switch-status-categories'),
    path('services/fetchCategories/byServices/', FetchCategoriesByServiceAPIView.as_view(),
         name='service-Name-categories'),
    path('services/filter/categories/', FilterAllCategoriesAPIView.as_view(), name='service-Name-categories'),

    path('Trainer/add/', AddNewTrainerAPIView.as_view(), name="add-new-trainer"),
    path('Trainer/update/', UpdateTrainerAPIView.as_view(), name="update-new-trainer"),
    path('Trainer/delete/', DeleteTrainerAPIView.as_view(), name="delete-new-trainer"),
    path('Trainer/fetchAll/', FetchAllTrainerListAPIView.as_view(), name="fetchAll-trainers"),
    path('Trainer/fetchById/', FetchTrainerByIdAPIView.as_view(), name="fetchById-new-trainer"),
    path('Trainer/switch/', SwitchTrainerStatusesAPIView.as_view(), name="switch-status-trainer"),

    path('Training/serviceFacility/add/', AddTrainingServiceAPIView.as_view(), name="add-new-trainer"),
    path('Training/serviceFacility/update/', UpdateTrainingServiceAPIView.as_view(), name="update-new-trainer"),
    path('Training/serviceFacility/delete/', DeleteTrainingServiceAPIView.as_view(), name="delete-new-trainer"),
    path('Training/serviceFacility/fetchAll/', FetchAllTrainingServicesAPIView.as_view(), name="fetchAll-trainers"),
    path('Training/serviceFacility/fetchById/', FetchTrainingServiceByIdAPIView.as_view(),
         name="fetchById-new-trainer"),
    path('Training/serviceFacility/switch/', SwitchTrainingServiceStatusAPIView.as_view(),
         name="switch-status-trainer"),
    path('Training/serviceFacility/serviceDuration/', UpdateServiceDurationAPIView.as_view(),
         name="switch-status-trainer"),

    path('Training/Booking/add/', CreateTrainingBookingAPIView.as_view(), name='add-training-booking'),
    path('Training/Booking/update/', UpdateTrainingBookingAPIView.as_view(), name='add-training-booking'),
    path('Training/Booking/delete/', DeleteTrainingBookingAPIView.as_view(), name='add-training-booking'),
    path('Training/Booking/fetchAll/', FetchAllTrainingBookingsAPIView.as_view(), name='add-training-booking'),
    path('Training/booking/switch/', SwitchTrainingBookingStatusAPIView.as_view(), name='switch-Training-booking'),

    path('Walking/duration/add/', AddWalkingDurationAPIView.as_view(), name='add-walking-duration'),
    path('Walking/duration/update/', UpdateWalkingDurationAPIView.as_view(), name='update-walking-duration'),
    path('Walking/duration/delete/', DeleteWalkingDurationAPIView.as_view(), name='delete-walking-duration'),
    path('Walking/duration/fetchAll/', FetchAllWalkingDurationsAPIView.as_view(), name='fetchAll-walking-duration'),
    path('Walking/duration/switch/', SwitchWalkingDurationStatusAPIView.as_view(), name='switch-walking-duration'),

    path('Walker/add/', AddNewWalkerAPIView.as_view(), name='add-walker'),
    path('Walker/update/', UpdateWalkerAPIView.as_view(), name='update-walker'),
    path('Walker/delete/', DeleteWalkerAPIView.as_view(), name='delete-walker'),
    path('Walker/fetchAll/', FetchAllWalkerListAPIView.as_view(), name='fetchAll-walker'),
    path('Walker/switch/', SwitchWalkerStatusesAPIView.as_view(), name='switch-walker'),

    path('Walking/booking/add/', CreateWalkingBookingAPIView.as_view(), name='add-Walking-booking'),
    path('Walking/booking/update/', UpdateWalkingBookingAPIView.as_view(), name='update-Walking-booking'),
    path('Walking/booking/delete/', DeleteWalkingBookingAPIView.as_view(), name='delete-Walking-booking'),
    path('Walking/booking/fetchAll/', FetchAllWalkingBookingsAPIView.as_view(), name='fetchAll-Walking-bookings'),
    path('Walking/booking/switch/', SwitchWalkingBookingStatusAPIView.as_view(), name='switch-walking-booking'),

    path('Daycare/careTaker/add/', AddNewDaycareTakerAPIView.as_view(), name='add-daycare'),
    path('Daycare/careTaker/update/', UpdateDaycareTakerAPIView.as_view(), name='update-daycare'),
    path('Daycare/careTaker/delete/', DeleteDaycareTakerAPIView.as_view(), name='delete-daycare'),
    path('Daycare/careTaker/fetchAll/', FetchAllDaycareTakerListAPIView.as_view(), name='fetchAll-daycare'),
    path('Daycare/careTaker/fetchById/', FetchDaycareTakerByIdAPIView.as_view(), name='fetchById-daycare'),
    path('Daycare/careTaker/switch/', SwitchDaycareTakerStatusesAPIView.as_view(), name='switch-daycare'),

    path('Daycare/Booking/add/', CreateDayCareBookingsAPIView.as_view(), name='add-daycare-booking'),
    path('Daycare/Booking/update/', UpdateDayCareBookingsAPIView.as_view(), name='update-daycare-booking'),
    path('Daycare/Booking/delete/', DeleteDayCareBookingsAPIView.as_view(), name='delete-daycare-booking'),
    path('Daycare/Booking/fetchAll/', FetchAllDayCareBookingsAPIView.as_view(), name='fetchAll-daycare-booking'),
    path('Daycare/Booking/switch/', SwitchDayCareBookingsStatusAPIView.as_view(), name='switch-daycare-booking'),

    path('PetSitter/add/', AddNewPetSitterAPIView.as_view(), name='add-pet-sitter'),
    path('PetSitter/update/', UpdatePetSitterAPIView.as_view(), name='update-pet-sitter'),
    path('PetSitter/delete/', DeletePetSitterAPIView.as_view(), name='delete-pet-sitter'),
    path('PetSitter/fetchAll/', FetchAllPetSitterListAPIView.as_view(), name='fetchAll-pet-sitters'),
    path('PetSitter/switch/', SwitchPetSitterStatusesAPIView.as_view(), name='switch-pet-sitter'),

    path('PetStore/add/', AddNewPetStoreAPIView.as_view(), name='add-pet-store'),
    path('PetStore/update/', UpdatePetStoreAPIView.as_view(), name='update-pet-store'),
    path('PetStore/delete/', DeletePetStoreAPIView.as_view(), name='delete-pet-store'),
    path('PetStore/fetchAll/', FetchAllPetStoreListAPIView.as_view(), name='fetchAll-pet-stores'),
    path('PetStore/switch/', SwitchPetStoreStatusesAPIView.as_view(), name='switch-pet-store'),
]
