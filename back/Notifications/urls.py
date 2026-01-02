from django.urls import path
from .views import SaveFirebaseTokenView
from Notifications.sendMessageNotification.views import SendMessageView

urlpatterns = [
    path("save_fcm_token/", SaveFirebaseTokenView.as_view(), name="save_firebase_token"),
    path("send-message/", SendMessageView.as_view(), name="send_message"),
]
