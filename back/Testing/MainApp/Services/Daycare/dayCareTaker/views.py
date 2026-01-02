from datetime import timedelta
from django.core.mail import send_mail
from django.utils import timezone
from django.utils.crypto import get_random_string
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import DaycareTakerSerializer
from MainApp.models import DaycareTaker


# Add/create new DaycareTaker
class AddNewDaycareTakerAPIView(APIView):
    def delete_expired_tokens(self):
        expired_tokens = DaycareTaker.objects.filter(reset_password_expiry__lt=timezone.now())
        expired_count = expired_tokens.count()
        expired_tokens.update(reset_password_token=None, reset_password_expiry=None)
        if expired_count > 0:
            print(f"Deleted {expired_count} expired tokens")

    def generate_user_token(self, user):
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        bearer_token = f"Bearer {access_token}"
        user.token = bearer_token
        user.save()
        return bearer_token

    def send_password_reset_link(self, email, token, fullname):
        password_reset_url = f"http://localhost:5173/serviceprovider/subuser/reset-password-v2/?token={token}"
        subject = "Create Your Password"
        message = f'Hello {fullname},\n\nPlease create your password using the link below:\n\n{password_reset_url}\n\nThank you!'
        from_email = 'noreply@example.com'
        recipient_list = [email]

        send_mail(subject, message, from_email, recipient_list, fail_silently=False)

    def post(self, request):
        email = request.data.get('email')
        contact_number = request.data.get('contact')

        if DaycareTaker.objects.filter(email=email).exists():
            return Response(
                {"detail": "DaycareTaker email already exists."},
                status=status.HTTP_400_BAD_REQUEST
            )
        if DaycareTaker.objects.filter(contact=contact_number).exists():
            return Response(
                {"detail": "DaycareTaker contact number already exists."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Check if boarder exists based on email
        daycareTaker = DaycareTaker.objects.filter(email=email).first()
        if daycareTaker:
            if not daycareTaker.is_password_created:
                token = get_random_string(length=32)
                daycareTaker.reset_password_token = token
                daycareTaker.reset_password_expiry = timezone.now() + timedelta(hours=1)
                daycareTaker.save()
                self.send_password_reset_link(email, token, daycareTaker.fullName)

                response_data = DaycareTakerSerializer(daycareTaker).data
                return Response({
                    'message': 'A link to create your password has been sent to your email.',
                    'userData': response_data,
                    'userAbilities': [{"action": "manage", "subject": "all"}]
                }, status=status.HTTP_200_OK)
            else:
                return Response({
                    'message': 'User with this email is already verified.'
                }, status=status.HTTP_400_BAD_REQUEST)

        # If boarder doesn't exist, create a new one
        serializer = DaycareTakerSerializer(data=request.data)
        if serializer.is_valid():
            daycareTaker = serializer.save()
            token = get_random_string(length=32)
            daycareTaker.reset_password_token = token
            daycareTaker.reset_password_expiry = timezone.now() + timedelta(hours=1)
            daycareTaker.save()
            self.send_password_reset_link(email, token, daycareTaker.fullName)

            response_data = DaycareTakerSerializer(daycareTaker).data
            return Response({'userData': response_data}, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateDaycareTakerAPIView(APIView):
    def post(self, request):
        id = request.query_params.get('id')
        try:
            daycareTaker = DaycareTaker.objects.get(pk=id)
        except DaycareTaker.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        email = request.data.get('email')
        contact = request.data.get('contact')
        if DaycareTaker.objects.filter(email=email).exclude(pk=id).exists():
            return Response({'detail': 'Email already in use.'}, status=status.HTTP_400_BAD_REQUEST)

        if DaycareTaker.objects.filter(contact=contact).exclude(pk=id).exists():
            return Response({'detail': 'Contact number already in use.'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = DaycareTakerSerializer(daycareTaker, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteDaycareTakerAPIView(APIView):
    def post(self, request):
        id = request.data.get('id')
        try:
            daycareTaker = DaycareTaker.objects.get(pk=id)
        except DaycareTaker.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        daycareTaker.delete()
        return Response({'detail': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class FetchAllDaycareTakerListAPIView(APIView):
    def post(self, request):
        facilities = DaycareTaker.objects.all().order_by('-createdAt')
        serializer = DaycareTakerSerializer(facilities, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class FetchDaycareTakerByIdAPIView(APIView):
    def post(self, request):
        # Expect 'id' to be provided in the request data for POST requests
        boarder_id = request.query_params.get('id')

        if boarder_id is None:
            return Response({'detail': 'ID not provided.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            daycareTaker = DaycareTaker.objects.get(pk=boarder_id)
        except DaycareTaker.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = DaycareTakerSerializer(daycareTaker)
        return Response(serializer.data, status=status.HTTP_200_OK)


class SwitchDaycareTakerStatusesAPIView(APIView):
    def post(self, request):
        id = request.data.get('id')
        boarderStatus = request.data.get('status')
        blocked = request.data.get('blocked')

        try:
            daycareTaker = DaycareTaker.objects.get(pk=id)
        except DaycareTaker.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = DaycareTakerSerializer(daycareTaker, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)