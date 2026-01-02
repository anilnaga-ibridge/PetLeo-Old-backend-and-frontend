from django.urls import path

from Training.ServiceFacility_list.views import AddTrainingServiceAPIView, UpdateTrainingServiceAPIView, \
    DeleteTrainingServiceAPIView, FetchAllTrainingServicesAPIView, FetchTrainingServiceByIdAPIView, \
    SwitchTrainingServiceStatusAPIView, UpdateServiceDurationAPIView
from Training.Trainer_list.views import AddNewTrainerAPIView, UpdateTrainerAPIView, DeleteTrainerAPIView, \
    FetchAllTrainerListAPIView, FetchTrainerByIdAPIView, SwitchTrainerStatusesAPIView
from Training.TrainingBookings_list.views import CreateTrainingBookingAPIView, DeleteTrainingBookingAPIView, \
    UpdateTrainingBookingAPIView, FetchAllTrainingBookingsAPIView, SwitchTrainingBookingStatusAPIView

"""
path('api/auth/Service/etc..,,..')
"""

urlpatterns = [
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
]