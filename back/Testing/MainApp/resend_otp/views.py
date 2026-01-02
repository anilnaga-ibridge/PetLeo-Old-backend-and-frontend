from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from ..models import MainUser
from .serializers import ResendOTPSerializer
from rest_framework.views import APIView
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from datetime import timedelta

import random
import string

from ..utils import send_otp_via_sms


class ResendOtpAPIView(APIView):
    permission_classes = [AllowAny]

    def get_naive_datetime(self, dt):
        # Remove microseconds and make datetime naive
        dt = dt.replace(microsecond=0)
        return dt.replace(tzinfo=None) if dt.tzinfo else dt

    def post(self, request):
        serializer = ResendOTPSerializer(data=request.data)
        if serializer.is_valid():
            contact = serializer.validated_data.get('contact')
            existing_user = MainUser.objects.filter(contact=contact).first()
            now = self.get_naive_datetime(timezone.now())
            expiry = now + timedelta(minutes=5)

            if not existing_user:
                otp = ''.join([str(random.randint(0, 9)) for _ in range(4)])
                existing_user = MainUser.objects.create(
                    contact=contact,
                    otp=otp,
                    otp_created_at=now,
                    otp_expiry=expiry,
                )
                send_otp_via_sms(contact, otp)
                # send_otp_via_email(existing_user, otp)

                return Response({'message': 'An OTP sent to your email, Please enter to verify'},
                                status=status.HTTP_201_CREATED)
            else:
                # Delete existing OTP
                existing_user.otp = None
                existing_user.otp_created_at = None
                existing_user.otp_expiry = None
                existing_user.save()

                # Generate new OTP
                otp = ''.join([str(random.randint(0, 9)) for _ in range(4)])
                existing_user.otp = otp
                existing_user.otp_created_at = timezone.now()
                existing_user.otp_expiry = existing_user.otp_created_at + timedelta(minutes=5)
                existing_user.save()

                return Response({'message': 'A new OTP has been sent to your email, please enter to verify'},
                                status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
