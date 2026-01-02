from django.urls import path
from Settings.BookingConfig.views import BookingConfigUpdateOrCreateView, FetchBookingConfigurationAPIView
from Settings.BusinessHours.views import (FetchBusinessHoursConfigAPIView, DeleteBreaksAPIView, UpdateBusinessHoursAPIView)
from Settings.GroomingHours.views import (UpdateGroomingHoursAPIView, FetchGroomingHoursConfigAPIView,
                                          GroomingDeleteBreaksAPIView)
from Settings.TrainingHours.views import (UpdateTrainingHoursAPIView, FetchTrainingHoursConfigAPIView,
                                          TrainingDeleteBreaksAPIView)
from Settings.Commission.views import AddNewCommission, UpdateCommission, DeleteCommission, FetchCommissionById, FetchAllCommissions

"""
path('api/auth/Settings/etc..,,..')
"""

urlpatterns = [
    # path('BookingConfig/updateNew/', UpdateBookingPriceConfigAPIView.as_view(), name='add-Booking-config'),
    path('BookingConfig/update/', BookingConfigUpdateOrCreateView.as_view(), name='update-Booking-config'),
    path('BookingConfig/fetch/', FetchBookingConfigurationAPIView.as_view(), name='fetch-Booking-config'),


    # path('BusinessHoursConfig/add/', AddNewBusinessHoursAPIView.as_view(), name='update-businessHours-config'),
    path('BusinessHoursConfig/update/', UpdateBusinessHoursAPIView.as_view(), name='update-businessHours-config'),
    path('BusinessHoursConfig/fetch/', FetchBusinessHoursConfigAPIView.as_view(), name='fetch-businessHours-config'),
    path('BusinessHoursConfig/delete/', DeleteBreaksAPIView.as_view(), name='delete-businessHours-config'),

    path('GroomingHoursConfig/update/', UpdateGroomingHoursAPIView.as_view(), name='update-groomingHours-config'),
    path('GroomingHoursConfig/fetch/', FetchGroomingHoursConfigAPIView.as_view(), name='fetch-groomingHours-config'),
    path('GroomingHoursConfig/delete/', GroomingDeleteBreaksAPIView.as_view(), name='delete-groomingHours-config'),

    path('TrainingHoursConfig/update/', UpdateTrainingHoursAPIView.as_view(), name='update-TrainingHours-config'),
    path('TrainingHoursConfig/fetch/', FetchTrainingHoursConfigAPIView.as_view(), name='fetch-TrainingHours-config'),
    path('TrainingHoursConfig/delete/', TrainingDeleteBreaksAPIView.as_view(), name='delete-TrainingHours-config'),

    path('Commission/add/', AddNewCommission.as_view(), name='add-new-commission'),
    # path('Commission/update/<int:pk>/', UpdateCommission.as_view(), name='update-commission'),
    path('Commission/update/', UpdateCommission.as_view(), name='update-commission'),
    path('Commission/delete/', DeleteCommission.as_view(), name='delete-commission'),
    path('Commission/fetchAll/', FetchAllCommissions.as_view(), name='fetch-all-commission'),
    path('Commission/fetchById/', FetchCommissionById.as_view(), name='fetch-byId-commission'),
]