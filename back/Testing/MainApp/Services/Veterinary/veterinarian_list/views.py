from datetime import timedelta
from django.core.mail import send_mail
from django.utils import timezone
from django.utils.crypto import get_random_string
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import VeterinarianListSerializer
from MainApp.models import Veterinarian


# Sends the category choices data in the response
# class VeterinaryCategoryChoicesAPIView(APIView):
#     def get(self, request):
#         categories = VeterinaryCategoryChoice.objects.all()
#         serializer = VeterinaryCategoryChoiceSerializer(categories, many=True)
#         return Response(serializer.data, status=status.HTTP_200_OK)


# Sends the service choices data in the response
# class VeterinaryServiceChoicesAPIView(APIView):
#     def get(self, request):
#         services = VeterinaryServiceChoice.objects.all()
#         serializer = VeterinaryServiceChoiceSerializer(services, many=True)
#         return Response(serializer.data, status=status.HTTP_200_OK)


# Add/create new Veterinarian
class AddNewVeterinarianAPIView(APIView):
    def delete_expired_tokens(self):
        expired_tokens = Veterinarian.objects.filter(reset_password_expiry__lt=timezone.now())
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
        contact_number = request.data.get('contact

        # Check if veterinarian exists based on email
        if Veterinarian.objects.filter(email=email).exists():
            return Response(
                {"detail": "Veterinarian email already exists."},
                status=status.HTTP_400_BAD_REQUEST
            )
        if Veterinarian.objects.filter(contact=contact_number).exists():
            return Response(
                {"detail": "Veterinarian contact number already exists."},
                status=status.HTTP_400_BAD_REQUEST
            )

        veterinarian = Veterinarian.objects.filter(email=email).first()
        if veterinarian:
            if not veterinarian.is_password_created:
                token = get_random_string(length=32)
                veterinarian.reset_password_token = token
                veterinarian.reset_password_expiry = timezone.now() + timedelta(hours=1)
                veterinarian.save()
                self.send_password_reset_link(email, token, veterinarian.fullName)

                response_data = VeterinarianListSerializer(veterinarian).data
                return Response({
                    'message': 'A link to create your password has been sent to your email.',
                    'userData': response_data,
                    'userAbilities': [{"action": "manage", "subject": "all"}]
                }, status=status.HTTP_200_OK)
            else:
                return Response({
                    'message': 'User with this email is already verified.'
                }, status=status.HTTP_400_BAD_REQUEST)

        # Create a new veterinarian
        serializer = VeterinarianListSerializer(data=request.data)
        if serializer.is_valid():
            veterinarian = serializer.save()
            token = get_random_string(length=32)
            veterinarian.reset_password_token = token
            veterinarian.reset_password_expiry = timezone.now() + timedelta(hours=1)
            veterinarian.save()
            self.send_password_reset_link(email, token, veterinarian.fullName)

            response_data = VeterinarianListSerializer(veterinarian).data
            return Response({'userData': response_data}, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateVeterinarianAPIView(APIView):
    def post(self, request):
        id = request.query_params.get('id')
        try:
            veterinarian = Veterinarian.objects.get(pk=id)
        except Veterinarian.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        email = request.data.get('email')
        contact = request.data.get('contact')
        if Veterinarian.objects.filter(email=email).exclude(pk=id).exists():
            return Response({'detail': 'Email already in use.'}, status=status.HTTP_400_BAD_REQUEST)

        if Veterinarian.objects.filter(contact=contact).exclude(pk=id).exists():
            return Response({'detail': 'Contact number already in use.'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = VeterinarianListSerializer(veterinarian, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteVeterinarianAPIView(APIView):
    def post(self, request):
        id = request.data.get('id')
        try:
            veterinarian = Veterinarian.objects.get(pk=id)
        except Veterinarian.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        veterinarian.delete()
        return Response({'detail': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class FetchAllVeterinarianListAPIView(APIView):
    def post(self, request):
        facilities = Veterinarian.objects.all().order_by('-createdAt')
        serializer = VeterinarianListSerializer(facilities, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class FetchVeterinarianByIdAPIView(APIView):
    permission_classes = [AllowAny]  # Adjust permissions as needed

    def post(self, request):
        # Expect 'id' to be provided in the request data for POST requests
        boarder_id = request.query_params.get('id')

        if boarder_id is None:
            return Response({'detail': 'ID not provided.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            veterinarian = Veterinarian.objects.get(pk=boarder_id)
        except Veterinarian.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = VeterinarianListSerializer(veterinarian)
        return Response(serializer.data, status=status.HTTP_200_OK)


class SwitchVeterinarianStatusesAPIView(APIView):
    def post(self, request):
        id = request.data.get('id')
        veterinarianStatus = request.data.get('status')
        blocked = request.data.get('blocked')

        try:
            veterinarian = Veterinarian.objects.get(pk=id)
        except Veterinarian.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = VeterinarianListSerializer(veterinarian, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

