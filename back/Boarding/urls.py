from django.urls import path
from Boarding.Boarder_list.views import (AddNewBoarderAPIView, UpdateBoarderAPIView, DeleteBoarderAPIView,
                                         SwitchBoarderStatusesAPIView, FetchBoarderByIdAPIView,
                                         FetchAllBoarderListAPIView)
from Boarding.Boarding_bookings.views import (CreateBoardingBookingAPIView, DeleteBoardingBookingAPIView,
                                              UpdateBoardingBookingAPIView, FetchAllBoardingBookingsAPIView,
                                              RetrieveBoardingBookingAPIView, SwitchBoardingBookingStatusAPIView)
from Boarding.Service_facility.views import (AddServiceFacilityAPIView, UpdateServiceFacilityAPIView,
                                             DeleteServiceFacilityAPIView, FetchServiceFacilityByIdAPIView,
                                             SwitchStatusAPIView,
                                             FetchAllServiceFacilitiesAPIView)

"""
path('api/auth/Service/etc..,,..')
"""

urlpatterns = [
    path('BoardingServiceFacility/add/', AddServiceFacilityAPIView.as_view(), name='create-service-facility'),
    path('BoardingServiceFacility/update/', UpdateServiceFacilityAPIView.as_view(), name='update-service-facility'),
    path('BoardingServiceFacility/delete/', DeleteServiceFacilityAPIView.as_view(), name='delete-service-facility'),
    path('BoardingServiceFacility/fetchAll/', FetchAllServiceFacilitiesAPIView.as_view(),
         name='fetch-all-service-facility'),
    path('BoardingServiceFacility/fetchById/', FetchServiceFacilityByIdAPIView.as_view(),
         name='fetch-service-facility'),
    path('BoardingServiceFacility/switchStatus/', SwitchStatusAPIView.as_view(), name='updateStatus-service-facility'),

    path('BoarderList/add/', AddNewBoarderAPIView.as_view(), name='add-new-boarder'),
    path('BoarderList/update/', UpdateBoarderAPIView.as_view(), name='update-boarder'),
    path('BoarderList/delete/', DeleteBoarderAPIView.as_view(), name='delete-boarder'),
    path('BoarderList/fetchAll/', FetchAllBoarderListAPIView.as_view(), name='fetchAll-boarder'),
    path('BoarderList/fetchById/', FetchBoarderByIdAPIView.as_view(), name='fetchById-boarder'),
    path('BoarderList/switchStatuses/', SwitchBoarderStatusesAPIView.as_view(), name='switch-boarder'),

    path('Boarding/Booking/add/', CreateBoardingBookingAPIView.as_view(), name='add-new-boarding-booking'),
    path('Boarding/Booking/update/', UpdateBoardingBookingAPIView.as_view(), name='update-boarding-booking'),
    path('Boarding/Booking/delete/', DeleteBoardingBookingAPIView.as_view(), name='delete-boarding-booking'),
    path('Boarding/Booking/fetchAll/', FetchAllBoardingBookingsAPIView.as_view(), name='fetchAll-boarding-booking'),
    path('Boarding/Booking/fetchById/', RetrieveBoardingBookingAPIView.as_view(), name='fetchByID-boarding-booking'),
    path('Boarding/Booking/switch/', SwitchBoardingBookingStatusAPIView.as_view(),
         name='switch-boarding-booking-status'),
]
