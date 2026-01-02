from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from Notifications.models import Notification
from Notifications.serializers import NotificationSerializer



class SuperAdminNotificationsAPIView(ListAPIView):
    serializer_class = NotificationSerializer
    # permission_classes = [AllowAny]

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user, is_read=False).order_by('-created_at')
