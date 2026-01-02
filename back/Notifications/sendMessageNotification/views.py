from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from Notifications.models import FirebaseToken, Message, MessageRecipient
from ServiceProvider.models import MainUser
from SuperAdmin.models import SuperAdmin
# from conf.firebase import send_push_notification  # Ensure this function is implemented



class SendMessageView(APIView):
    # permission_classes = [AllowAny]  # Uncomment when authentication is set up

    def post(self, request):
        is_superuser = request.data.get('is_superuser')
        if not is_superuser:
            return Response({"error": "Unauthorized"}, status=status.HTTP_403_FORBIDDEN)

        superAdmin = SuperAdmin.objects.filter(id=request.user.id).first()  # Use request.user
        if not superAdmin:
            return Response({'error': 'Must be an Admin!'}, status=status.HTTP_404_NOT_FOUND)

        content = request.data.get("content")
        if not content:
            return Response({"error": "Message content required"}, status=status.HTTP_400_BAD_REQUEST)

        # Fetch all MainUsers and create messages
        recipients = MainUser.objects.all()
        message = Message.objects.create(sender=superAdmin, content=content)

        # Bulk create message recipients
        message_recipients = [
            MessageRecipient(message=message, recipient=recipient) for recipient in recipients
        ]
        MessageRecipient.objects.bulk_create(message_recipients)

        # Bulk fetch Firebase tokens for recipients
        user_ids = [recipient.id for recipient in recipients]
        # firebase_tokens = FirebaseToken.objects.filter(user_id__in=user_ids)

        # Send push notifications in bulk
        # for token in firebase_tokens:
        #     send_push_notification(
        #         token=token.token,
        #         title="New Message",
        #         body=content,
        #         data={"message_id": str(message.id)}
        #     )

        return Response({"message": "Message sent successfully"}, status=status.HTTP_200_OK)
