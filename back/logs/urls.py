# logs/urls.py
from django.urls import path
from logs.views import SaveUserAPIView

urlpatterns = [
    path('log-action/', SaveUserAPIView.as_view(), name='log_user_action'),
]
