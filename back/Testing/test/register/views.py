import uuid

from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from django.utils import timezone
from datetime import timedelta
import random
from rest_framework_simplejwt.tokens import RefreshToken

from MainApp.test.businessInfo.serializers import ServiceSerializer
from MainApp.models import MainUser, Service
from .serializers import MainUserRegistrationSerializer


class MainUserRegistrationView(APIView):
    permission_classes = [AllowAny]

    def generate_UserToken(self, service_provider):
        refresh = RefreshToken.for_user(service_provider)
        access_token = str(refresh.access_token)
        bearer_token = f"Bearer {access_token}"
        service_provider.token = bearer_token
        service_provider.save()
        return bearer_token

    def post(self, request):
        serializer = MainUserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            fullname = serializer.validated_data.get('fullname')
            contact = serializer.validated_data.get('contact')
            email = serializer.validated_data.get('email')
            # age = serializer.validated_data.get('age')
            # gender = serializer.validated_data.get('gender')

            existing_user = MainUser.objects.filter(contact=contact).first()

            if not existing_user:
                otp = ''.join([str(random.randint(0, 9)) for _ in range(4)])
                now = timezone.now()
                expiry = now + timedelta(minutes=5)
                user = MainUser.objects.create(
                    fullname=fullname,
                    contact=contact,
                    email=email,
                    otp=otp,
                    otp_created_at=now,
                    otp_expiry=expiry,
                )
                # user.set_password(password)
                # user.services.set(services)  # Assign services to the user
                user.save()

                # send_otp_via_sms(contact, otp)

                token = self.generate_UserToken(user)
                user_serializer = MainUserRegistrationSerializer(user)
                return Response({
                    'message': 'An OTP has been sent to your mobile number. Please enter it to verify.',
                    'user_data': user_serializer.data,
                    'userAbilities': [{'action': 'manage', 'subject': 'all'}]
                }, status=status.HTTP_201_CREATED)
            else:
                if existing_user.is_verified:
                    token = self.generate_UserToken(existing_user)
                    existing_user_serializer = MainUserRegistrationSerializer(existing_user)
                    return Response({
                        'message': 'User already exists and is verified. Proceed to Login.',
                        'user_data': existing_user_serializer.data,
                    }, status=status.HTTP_400_BAD_REQUEST)
                else:
                    otp = ''.join([str(random.randint(0, 9)) for _ in range(4)])
                    existing_user.fullname = fullname
                    existing_user.email = email
                    existing_user.otp = otp
                    existing_user.otp_created_at = timezone.now()
                    existing_user.otp_expiry = existing_user.otp_created_at + timedelta(minutes=5)
                    # existing_user.role = role
                    # existing_user.set_password(password)
                    # existing_user.services.set(services)  # Update services
                    existing_user.save()

                    # send_otp_via_sms(contact, otp)

                    token = self.generate_UserToken(existing_user)
                    existing_user_serializer = MainUserRegistrationSerializer(existing_user)
                    return Response({
                        'message': 'A new OTP has been sent to your mobile number. Please enter it to verify.',
                        'user_data': existing_user_serializer.data,
                        'userAbilities': [{'action': 'manage', 'subject': 'all'}],
                    }, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class FetchAllServices(APIView):
    def post(self, request):
        services = Service.objects.all()
        serialized_services = ServiceSerializer(services, many=True)
        return Response({'services': serialized_services.data}, status=status.HTTP_200_OK)


class UserDetailsAPIView(APIView):
    permission_classes = []

    def get(self, request, format=None):
        user = request.user
        serializer = MainUserRegistrationSerializer(user)
        return Response(serializer.data, status=status.HTTP_200_OK)


class FetchServiceProviderByID(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request, format=None):
        id = request.query_params.get('id')
        if not id:
            return Response({'message': 'user ID is required in query parameters.'})

        try:
            user = MainUser.objects.get(id=id)
            serializer = MainUserRegistrationSerializer(user)  # Pass the user instance to the serializer
            return Response({'message': 'User Fetched successfully', 'user_data': serializer.data},
                            status=status.HTTP_200_OK)
        except MainUser.DoesNotExist:
            return Response({'message': 'User not found'}, status=status.HTTP_404_NOT_FOUND)


class ServiceProviderUpdateAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        pk = request.query_params.get('id')
        try:
            service_provider = MainUser.objects.get(pk=pk)
        except MainUser.DoesNotExist:
            return Response({'error': 'ServiceProvider not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = MainUserRegistrationSerializer(service_provider, data=request.data)

        if serializer.is_valid():
            serializer.validated_data['is_newUser'] = False
            serializer.save()
            return Response(serializer.data)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        # return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# Delete Admin/ServiceProvider/main user
class DeleteServiceProvider(APIView):
    def post(self, request):
        id = request.query_params.get('id', None)
        if id is None:
            return Response({'error': 'User ID is required in parameters'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            service_provider = MainUser.objects.get(id=uuid.UUID(id))
            # user = User.objects.get(id=uuid.UUID(id))
            service_provider.delete()
            # user.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        # except (ServiceProvider.DoesNotExist, User.DoesNotExist):
        except MainUser.DoesNotExist:
            return Response({'error': 'User/ServiceProvider Not found'}, status=status.HTTP_404_NOT_FOUND)
