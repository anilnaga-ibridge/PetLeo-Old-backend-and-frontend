from django.urls import path
from Prescription.views import PrescriptionCreateAPIView, PrescriptionUpdateAPIView

""""
api/auth/prescription/..../.../
"""

urlpatterns = [
    path('create/',PrescriptionCreateAPIView.as_view(), name='add-prescription'),
    path('update/',PrescriptionUpdateAPIView.as_view(), name='update-prescription'),
]