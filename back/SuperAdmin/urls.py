from django.urls import path
from SuperAdmin.views import (SuperAdminLoginAPIView, ResetPasswordAPIView, ForgotPassword, DeleteMainUserAPIView,
                              FetchAllServiceEmployeesData, FetchAllCustomersAndPetsBySuperAdminAPIView)
from SuperAdmin.AllServiceBookings.views import FetchAllServiceBookingsData, DeleteServiceBooking, SwitchBookingStatusAPI
from SuperAdmin.SupportTeam.views import FetchAllTicketsAPIView, SwitchStatusAPIView

from SuperAdmin.CreateServiceCategories.views import (DeleteCategoryAPIView, CreateCategoryAPI, UpdateCategoryAPIView,
                                                      FetchAllCategoriesWithServicesAPIView, FilterAllCategoriesAPIView,
                                                      FetchCategoriesByServiceAPIView, SwitchCategoryStatusAPIView)

from SuperAdmin.CreateServiceFacilies.views import (CreateServiceFacilityAPI, DeleteServiceFacilityAPIView,
                                                    FetchAllServiceFacilitiesWithServicesAPIView,
                                                    # FilterAllServiceFacilitiesAPIView,
                                                    FetchServiceFacilitiesByServiceAPIView, UpdateServiceFacilityAPIView,
                                                    SwitchServiceFacilityStatusAPIView)

# from SuperAdmin.Veterinary.Vitals.VitalsProperties.views import (CreateVitalPropertyAPI, UpdateVitalPropertyAPI, DeleteVitalPropertyAPI,
#                                                                  FetchAllVitalPropertiesAPI)
# from SuperAdmin.Veterinary.Vitals.VitalsValues.views import (BulkCreatePetVitalValuesAPI, BulkDeletePetVitalValuesAPI,
#                                                              BulkUpdatePetVitalValuesAPI, FetchAllPetVitalValuesAPI)

from SuperAdmin.Veterinary.DynamicProperty.views import (CreateDynamicPropertyAPI, DeleteDynamicPropertyAPI,
                                                                               FetchAllDynamicPropertiesAPI, FetchDynamicPropertiesByModule,
                                                                               UpdateDynamicPropertyAPI)
# from SuperAdmin.Veterinary.DynamicValue.views import (CreateDynamicValuesAPI, UpdateDynamicValueAPI, DeleteDynamicValueAPI,
#                                                       FetchAllDynamicValuesAPI, FetchDynamicValuesByModuleAPI)
from SuperAdmin.Veterinary.DynamicModule.views import (CreateDynamicModuleAPI, UpdateDynamicModuleAPI, DeleteDynamicModuleAPI, 
                                                       FetchAllDynamicModuleAPI, SwitchDynamicModuleStatusAPIView)

from SuperAdmin.Veterinary.DefaultParamValues.views import (CreateDefaultValuesForParams, UpdateDefaultValuesForParams,
                                                            DeleteDefaultValuesForParams, FetchValuesByPropertyId, 
                                                            FetchAllValues, FetchDynamicPrescriptionData,
                                                            DynamicPropertyByModuleView, ModuleWithPropertiesView,
                                                            DynamicPropertyExportView, DynamicPropertyImportView, 
                                                            IdentifierValuesFromDynamicTable, FetchAllDynamicModuleDataAPIView)

from SuperAdmin.DynamicTables import (DynamicTableView, DynamicTableUpdateView, DynamicTableDeleteView, FetchAllDynamicTablesData,
                                      DynamicTableFetchAll, DynamicTableFetchById, DynamicTableImportView, DynamicTableExportView, DynamicTableColumnFetchAPIView)

from SuperAdmin.StaffRolesAndPermissions.views import CreateRoleAPIView, UpdateRoleAPIView, FetchStaffRolesByUserIdAPIView, DeleteRoleAPIView, FetchStaffRolesByRoleIdAPIView

from SuperAdmin.Employees.views import (AddServiceEmployeeAPIView, UpdateServiceEmployeeAPIView, DeleteServiceEmployeeAPIView,
                                   FetchServiceEmployeeByRoleAPIView, SwitchEmployeeStatusesAPIView)

from SuperAdmin.Clients.views import FetchAllUsersAPIView, FetchMainUserByID, FilterAllUsersAPIView

"""
path('api/auth/SuperAdmin/....')
"""

urlpatterns = [
    path('login/', SuperAdminLoginAPIView.as_view(), name="superAdmin-login"),
    path('allServicesBookings/fetchAll/', FetchAllServiceBookingsData.as_view(), name="fetch-all-bookings"),
    path('allServicesBookings/delete/', DeleteServiceBooking.as_view(), name="delete-booking"),
    path('allServicesBookings/switch/', SwitchBookingStatusAPI.as_view(), name="delete-booking"),
    path('reset-password/', ResetPasswordAPIView.as_view(), name='reset-password'),
    path('forgot-password/', ForgotPassword.as_view(), name='forgot-password'),
    path('delete/mainUser/', DeleteMainUserAPIView.as_view(), name='delete-main-user'),
    path('employees/fetchAll/', FetchAllServiceEmployeesData.as_view(), name='fetchAll-service-emps'),
    path('owners/pets/fetchAll/', FetchAllCustomersAndPetsBySuperAdminAPIView.as_view(), name='fetchAll-oweners-pets'),
    path('support/team/fetchAll/', FetchAllTicketsAPIView.as_view(), name='fetchAll-support-team'),
    path('support/team/switchStatus/', SwitchStatusAPIView.as_view(), name='switch-status'),
    
    # path('service/category/add/', AddCategoryAPIView.as_view(), name='add-service-category'),
    path('service/category/create/', CreateCategoryAPI.as_view(), name='create-service-category'),
    path('service/category/update/', UpdateCategoryAPIView.as_view(), name='update-service-category'),
    path('service/category/delete/', DeleteCategoryAPIView.as_view(), name='delete-service-category'),
    path('service/category/fetchAll/', FetchAllCategoriesWithServicesAPIView.as_view(), name='fetchAll-service-category'),
    path('service/category/filter/', FilterAllCategoriesAPIView.as_view(), name='filter-service-category'),
    path('service/category/fetchByService/', FetchCategoriesByServiceAPIView.as_view(), name='fetchByService-service-category'),
    path('service/category/switch/', SwitchCategoryStatusAPIView.as_view(), name='switch-service-category'),
    
    path('service/facility/create/', CreateServiceFacilityAPI.as_view(), name='create-service-facilty'),
    path('service/facility/update/', UpdateServiceFacilityAPIView.as_view(), name='update-service-facilty'),
    path('service/facility/delete/', DeleteServiceFacilityAPIView.as_view(), name='delete-service-facilty'),
    path('service/facility/fetchAll/', FetchAllServiceFacilitiesWithServicesAPIView.as_view(), name='fetchAll-service-facilty'),
    path('service/facility/fetchByService/', FetchServiceFacilitiesByServiceAPIView.as_view(), name='fetchByService-service-facilty'),
    path('service/facility/switch/', SwitchServiceFacilityStatusAPIView.as_view(), name='switch-service-facilty'),
    
    # path('vitals/property/create/', CreateVitalPropertyAPI.as_view(), name='create-vitals-property'),
    # path('vitals/property/update/', UpdateVitalPropertyAPI.as_view(), name='update-vitals-property'),
    # path('vitals/property/delete/', DeleteVitalPropertyAPI.as_view(), name='delete-vitals-property'),
    # path('vitals/property/fetchAll/', FetchAllVitalPropertiesAPI.as_view(), name='fetchAll-vitals-property'),
    
    path('module/create/', CreateDynamicModuleAPI.as_view(), name='create-module'),
    path('module/update/', UpdateDynamicModuleAPI.as_view(), name='update-module'),
    path('module/delete/', DeleteDynamicModuleAPI.as_view(), name='delete-module'),
    path('module/fetchAll/', FetchAllDynamicModuleAPI.as_view(), name='fetchAll-module'),
    path('module/switch/', SwitchDynamicModuleStatusAPIView.as_view(), name='switch-module-status'),
    
    path('dynamic/property/create/', CreateDynamicPropertyAPI.as_view(), name='create-dynamic-property'),
    path('dynamic/property/delete/', DeleteDynamicPropertyAPI.as_view(), name='delete-dynamic-property'),
    path('dynamic/property/update/', UpdateDynamicPropertyAPI.as_view(), name='update-dynamic-property'),
    path('dynamic/property/fetchAll/', FetchAllDynamicPropertiesAPI.as_view(), name='fetchAll-dynamic-property'),
    path('dynamic/property/fetchByModule/', FetchDynamicPropertiesByModule.as_view(), name='fetchByModule-dynamic-property'),
    
    # path('dynamic/value/create/', CreateDynamicValuesAPI.as_view(), name='create-vitals-value'),
    # path('dynamic/value/update/', UpdateDynamicValueAPI.as_view(), name='update-vitals-value'),
    # path('dynamic/value/delete/', DeleteDynamicValueAPI.as_view(), name='delete-vitals-value'),
    # path('dynamic/value/fetchAll/', FetchAllDynamicValuesAPI.as_view(), name='fetchAll-vitals-value'),
    # path('dynamic/value/fetchByModule/', FetchDynamicValuesByModuleAPI.as_view(), name='fetch-values-by-module'),
    
    path('default/params/value/create/', CreateDefaultValuesForParams.as_view(), name='create-default-value'),
    path('default/params/value/update/', UpdateDefaultValuesForParams.as_view(), name='update-default-value'),
    path('default/params/value/delete/', DeleteDefaultValuesForParams.as_view(), name='delete-default-value'),
    path('default/params/value/fetchByProperty/', FetchValuesByPropertyId.as_view(), name='fetchByProperty-default-value'),
    path('default/params/value/fetchAll/', FetchAllValues.as_view(), name='fetchAll-default-value'),
    path('default/params/values/fetchByModule/', DynamicPropertyByModuleView.as_view(), name='fetchAll'),
    path('default/params/values/fetchEverything/', ModuleWithPropertiesView.as_view(), name='fetchEverything'),
    path('default/params/values/export/', DynamicPropertyExportView.as_view(), name='export'),
    path('default/params/values/import/', DynamicPropertyImportView.as_view(), name='import'),
    
    path('default/params/value/prescriptionData/', FetchDynamicPrescriptionData.as_view(), name='prescription-data'),
    path('dynamic/table/column/fetch/', DynamicTableColumnFetchAPIView.as_view(), name='table-column'),
    path('dynamic/table/identities/fetch/', IdentifierValuesFromDynamicTable.as_view(), name='table-identity-properties'),
    path('dynamic/table/identities/fetchAll/', FetchAllDynamicModuleDataAPIView.as_view(), name='table-identity-properties'),
    
    path('dynamic-form/create/', DynamicTableView.as_view(), name='dynamic_form-create'),
    path('dynamic-form/update/', DynamicTableUpdateView.as_view(), name='dynamic_form-update'),
    path('dynamic-form/delete/', DynamicTableDeleteView.as_view(), name='dynamic_form-delete'),
    path('dynamic-form/fetchAll/', DynamicTableFetchAll.as_view(), name='dynamic_form-fetchAll'),
    path('dynamic-form/fetchAll/tables/', FetchAllDynamicTablesData.as_view(), name='dynamic_form-fetchAll'),
    path('dynamic-form/fetchById/', DynamicTableFetchById.as_view(), name='dynamic_form-fetchByID'),
    path('dynamic-form/file/import/', DynamicTableImportView.as_view(), name='dynamic_form_file-import'),
    path('dynamic-form/file/export/', DynamicTableExportView.as_view(), name='dynamic_form_file-export'),
    
    path('staff/rolesAndPermissions/create/', CreateRoleAPIView.as_view(), name='create-staff-roles'),
    path('staff/rolesAndPermissions/update/', UpdateRoleAPIView.as_view(), name='update-staff-roles'),
    path('staff/rolesAndPermissions/fetchByUserId/', FetchStaffRolesByUserIdAPIView.as_view(), name='fetchAll-staff-roles'),
    path('staff/rolesAndPermissions/fetchByRoleId/', FetchStaffRolesByRoleIdAPIView.as_view(), name='fetch-staff-roles'),
    path('staff/rolesAndPermissions/delete/', DeleteRoleAPIView.as_view(), name='create-staff-roles'),
    
    path('fetchAllUsers/', FetchAllUsersAPIView.as_view(), name='fetch-all-users'),
    path('fetchUsersById/', FetchMainUserByID.as_view(), name='fetch-ById-users'),
    path('filterAllUsers/', FilterAllUsersAPIView.as_view(), name='filter-all-users'),
    
    path('Employee/add/', AddServiceEmployeeAPIView.as_view(), name='add-new-employee'),
    path('Employee/update/', UpdateServiceEmployeeAPIView.as_view(), name='update-employee'),
    path('Employee/delete/', DeleteServiceEmployeeAPIView.as_view(), name='delete-employee'),
    path('Employee/fetchAll/', FetchAllServiceEmployeesData.as_view(), name='fetch-all-employees'),
    path('Employee/fetchByRole/', FetchServiceEmployeeByRoleAPIView.as_view(), name='fetch-By-role-employee'),
    path('Employee/switch/', SwitchEmployeeStatusesAPIView.as_view(), name='switch-status'),
]
