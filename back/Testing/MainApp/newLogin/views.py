from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .serializers import RegisterSerializer, FetchMainUserSerializer, UpdateMainUserSerializer
from ..models import MainUser, Subuser
import random
from django.utils import timezone
from datetime import timedelta
from ..utils import send_otp_via_sms
from rest_framework_simplejwt.tokens import RefreshToken
from back.Testing.GenerateJWTAuthToken import generate_jwt_token



class RegisterAPIView(APIView):
    permission_classes = [AllowAny]
    # def generate_user_token(self, user):
    #     refresh = RefreshToken.for_user(user)
    #     access_token = str(refresh.access_token)
    #     bearer_token = f"Bearer {access_token}"
    #     user.token = bearer_token
    #     user.save()
    #     return bearer_token

    def delete_expired_otps(self):
        expired_otps = MainUser.objects.filter(otp_expiry__lt=timezone.now())
        expired_count = expired_otps.count()
        expired_otps.update(otp=None, otp_expiry=None)
        if expired_count > 0:
            print(f"Deleted {expired_count} expired OTPs")

    def post(self, request, format=None):
        serializer = RegisterSerializer(data=request.data)

        if serializer.is_valid():
            contact = serializer.validated_data.get('contact')

            try:
                user = MainUser.objects.get(contact=contact)
                if Subuser.objects.filter(contact=contact).exists():
                    return Response({'error': 'Phone number already exists in Subuser database.'},
                                    status=status.HTTP_400_BAD_REQUEST)
                if user.is_verified:
                    return Response({
                        'message': 'User with this contact is already verified.'
                    }, status=status.HTTP_400_BAD_REQUEST)
                else:
                    user.otp = None
                    user.otp_expiry = None
                    user.save()

                    # Generate OTP and update user details
                    otp = ''.join([str(random.randint(0, 9)) for _ in range(4)])
                    user.contactName = serializer.validated_data.get('contactName')
                    user.otp = otp
                    user.otp_created_at = timezone.now()
                    user.otp_expiry = timezone.now() + timedelta(seconds=30)
                    user.status = 'Pending'
                    user.save()
                    send_otp_via_sms(contact, otp)

                    # Prepare response data
                    user_data = {
                        'id': user.id,
                        'contact': user.contact,
                        'role': user.role,
                        'user_role': user.user_role,
                        'contactName': user.contactName,
                        'is_verified': user.is_verified,
                        'is_email_verified': user.is_email_verified,
                        'is_businessOverview_verified': user.is_businessOverview_verified,
                        'is_businessDetails_verified': user.is_businessDetails_verified,
                        'is_documents_verified': user.is_documents_verified,
                        'is_allFields_verified': user.is_allFields_verified,
                        # Add other fields you want to include in the response
                    }

                    return Response({
                        'message': 'Registration successful. An OTP has been sent to your mobile number.'
                                   'Please enter it to verify.',
                        'userData': serializer.validated_data,
                        'user_data': user_data,
                        'token': user.token,
                        'userAbilities': [{"action": "manage", "subject": "all"}]

                    }, status=status.HTTP_200_OK)

            except MainUser.DoesNotExist:

                # If valid, create the user
                user = serializer.save()

                # Generate OTP and update user details
                otp = ''.join([str(random.randint(0, 9)) for _ in range(4)])
                user.contactName = serializer.validated_data.get('contactName')
                user.otp = otp
                user.otp_created_at = timezone.now()
                user.otp_expiry = timezone.now() + timedelta(seconds=30)
                user.status = 'Pending'
                user.save()
                # send_otp_via_sms(contact, otp)
                # token = self.generate_user_token(user)
                token = generate_jwt_token(user)

                # Prepare response data
                user_data = {
                    'id': user.id,
                    'contact': user.contact,
                    'role': user.role,
                    'user_role': user.user_role,
                    'contactName': user.contactName,
                    'is_verified': user.is_verified,
                    'is_email_verified': user.is_email_verified,
                    'is_businessOverview_verified': user.is_businessOverview_verified,
                    'is_businessDetails_verified': user.is_businessDetails_verified,
                    'is_allFields_verified': user.is_allFields_verified,
                    # Add other fields you want to include in the response
                }

                return Response({
                    'message': 'Registration successful. An OTP has been sent to your mobile number.'
                               'Please enter it to verify.',
                    'userData': serializer.validated_data,
                    'user_data': user_data,
                    'userAbilities': [{"action": "manage", "subject": "all"}],
                    'accessToken': user.token,

                }, status=status.HTTP_201_CREATED)
        else:
            # If not valid, return validation errors
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class FetchMainUserByID(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request, format=None):
        id = request.query_params.get('id')
        if not id:
            return Response({'message': 'user ID is required in query parameters.'})

        try:
            user = MainUser.objects.get(id=id)
            serializer = FetchMainUserSerializer(user)  # Pass the user instance to the serializer
            return Response({'message': 'User Fetched successfully', 'user_data': serializer.data},
                            status=status.HTTP_200_OK)
        except MainUser.DoesNotExist:
            return Response({'message': 'User not found'}, status=status.HTTP_404_NOT_FOUND)


class UpdateMainUserAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        pk = request.query_params.get('id')
        try:
            user = MainUser.objects.get(pk=pk)
        except MainUser.DoesNotExist:
            return Response({'error': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = UpdateMainUserSerializer(user, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
