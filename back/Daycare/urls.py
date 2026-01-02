from django.urls import path
from Daycare.dayCareBookings.views import (CreateDayCareBookingsAPIView, UpdateDayCareBookingsAPIView,
                                           DeleteDayCareBookingsAPIView, FetchAllDayCareBookingsAPIView,
                                           SwitchDayCareBookingsStatusAPIView)
from Daycare.dayCareTaker.views import (AddNewDaycareTakerAPIView, UpdateDaycareTakerAPIView, DeleteDaycareTakerAPIView,
                                        FetchAllDaycareTakerListAPIView, FetchDaycareTakerByIdAPIView,
                                        SwitchDaycareTakerStatusesAPIView)

"""
path('api/auth/Service/etc..,,..')
"""


urlpatterns = [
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
]