from django.urls import path

from Walking.duration.views import AddWalkingDurationAPIView, UpdateWalkingDurationAPIView, \
    DeleteWalkingDurationAPIView, FetchAllWalkingDurationsAPIView, SwitchWalkingDurationStatusAPIView
from Walking.walker.views import AddNewWalkerAPIView, UpdateWalkerAPIView, DeleteWalkerAPIView, \
    FetchAllWalkerListAPIView, SwitchWalkerStatusesAPIView
from Walking.walking_bookings.views import CreateWalkingBookingAPIView, UpdateWalkingBookingAPIView, \
    DeleteWalkingBookingAPIView, FetchAllWalkingBookingsAPIView, SwitchWalkingBookingStatusAPIView

"""
path('api/auth/Service/etc..,,..')
"""

urlpatterns = [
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
]