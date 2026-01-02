from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from django.utils import timezone
from datetime import timedelta
import random
from ..models import MainUser
from .serializers import LoginSerializer
from ..utils import send_otp_via_sms
from back.Testing.GenerateJWTAuthToken import generate_jwt_token


class LoginAPIView(APIView):
    permission_classes = [AllowAny]

    def delete_expired_otps(self):
        expired_otps = MainUser.objects.filter(otp_expiry__lt=timezone.now())
        expired_count = expired_otps.count()
        expired_otps.update(otp=None, otp_expiry=None)
        if expired_count > 0:
            print(f"Deleted {expired_count} expired OTPs")

    def post(self, request, format=None):
        self.delete_expired_otps()  # Clean up expired OTPs

        serializer = LoginSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        contact = serializer.validated_data.get('contact')
        contactName = serializer.validated_data.get('contactName')
        existing_user = MainUser.objects.filter(contact=contact).first()

        if not existing_user:
            return Response({
                'message': 'User does not exist. Please register first.'
            }, status=status.HTTP_404_NOT_FOUND)

        if not existing_user.is_verified:
            return Response({
                'message': 'User is not verified. Please verify your account through Registration first.'
            }, status=status.HTTP_403_FORBIDDEN)

        existing_user.contactName = contactName  # Ensure contactName is updated
        existing_user.otp = ''.join([str(random.randint(0, 9)) for _ in range(4)])
        existing_user.otp_created_at = timezone.now()
        existing_user.otp_expiry = existing_user.otp_created_at + timedelta(seconds=30)
        existing_user.save()

        # send_otp_via_sms(contact, existing_user.otp)
        newToken = generate_jwt_token(existing_user)

        return Response({
            'message': 'A new OTP has been sent to your mobile number. Please enter it to verify.',
            'user_data': serializer.validated_data,
            'userAbilities': [{"action": "manage", "subject": "all"}],
            'accessToken': newToken,
        }, status=status.HTTP_200_OK)

