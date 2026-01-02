# from rest_framework import status
# from rest_framework.decorators import api_view
# from rest_framework.permissions import AllowAny
# from rest_framework.response import Response
# from ServiceProvider.models import MainUser
# from .serializers import ResendOTPSerializer
# from rest_framework.views import APIView
# from django.utils import timezone
# from django.core.mail import send_mail
# from django.conf import settings
# from datetime import timedelta
#
# import random
# import string
#
# from utils import send_otp_via_sms
#
#
# class ResendOtpAPIView(APIView):
#     permission_classes = [AllowAny]
#
#     def get_naive_datetime(self, dt):
#         # Remove microseconds and make datetime naive
#         dt = dt.replace(microsecond=0)
#         return dt.replace(tzinfo=None) if dt.tzinfo else dt
#
#     def post(self, request):
#         serializer = ResendOTPSerializer(data=request.data)
#         if serializer.is_valid():
#             contact = serializer.validated_data.get('contact')
#             existing_user = MainUser.objects.filter(contact=contact).first()
#             now = self.get_naive_datetime(timezone.now())
#             expiry = now + timedelta(days=1)
#
#             if not existing_user:
#                 otp = ''.join([str(random.randint(0, 9)) for _ in range(4)])
#                 existing_user = MainUser.objects.create(
#                     contact=contact,
#                     otp=otp,
#                     otp_created_at=now,
#                     otp_expiry=expiry,
#                 )
#                 send_otp_via_sms(contact, otp)
#                 # send_otp_via_email(existing_user, otp)
#
#                 return Response({'message': 'An OTP sent to your email, Please enter to verify'},
#                                 status=status.HTTP_201_CREATED)
#             else:
#                 # Delete existing OTP
#                 existing_user.otp = None
#                 existing_user.otp_created_at = None
#                 existing_user.otp_expiry = None
#                 existing_user.save()
#
#                 # Generate new OTP
#                 otp = ''.join([str(random.randint(0, 9)) for _ in range(4)])
#                 existing_user.otp = otp
#                 existing_user.otp_created_at = timezone.now()
#                 existing_user.otp_expiry = existing_user.otp_created_at + timedelta(days=1)
#                 existing_user.save()
#
#                 return Response({'message': 'A new OTP has been sent to your email, please enter to verify'},
#                                 status=status.HTTP_200_OK)
#
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from ServiceProvider.models import MainUser
from .serializers import ResendOTPSerializer
from rest_framework.views import APIView
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from datetime import timedelta
import random

from utils import send_otp_via_sms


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
            expiry = now + timedelta(days=1)

            if not existing_user:
                otp = ''.join([str(random.randint(0, 9)) for _ in range(4)])
                print(f'Generated new OTP for new user: {otp}')
                existing_user = MainUser(
                    contact=contact,
                    otp=otp,
                    otp_created_at=now,
                    otp_expiry=expiry,
                )
                existing_user.save()
                print(f'New user with OTP saved to database: {existing_user}')
                # send_otp_via_sms(contact, otp)
                return Response({'message': 'An OTP has been sent to your contact, please verify.'},
                                status=status.HTTP_201_CREATED)
            else:
                if not existing_user.otp_expiry or self.get_naive_datetime(existing_user.otp_expiry) <= now:
                    otp = ''.join([str(random.randint(0, 9)) for _ in range(4)])
                    print(f'Generated new OTP for existing user: {otp}')
                    existing_user.otp = otp
                    existing_user.otp_created_at = now
                    existing_user.otp_expiry = expiry
                    existing_user.save()
                    print(f'Updated user with new OTP saved to database: {existing_user}')
                    # send_otp_via_sms(contact, otp)
                    return Response({'message': 'Your OTP had expired. A new OTP has been sent.'},
                                    status=status.HTTP_200_OK)
                else:
                    print(f'Current time: {now}, User OTP expiry: {self.get_naive_datetime(existing_user.otp_expiry)}')
                    print(f'OTP still valid for user: {existing_user.contact}')
                    return Response({'message': 'Your OTP is still valid. Please use the existing OTP.'},
                                    status=status.HTTP_200_OK)

        return Response(
            print('Error sending the otp because:', serializer.errors),
            {'error': 'Error sending the otp! Please try again later.'}, status=status.HTTP_400_BAD_REQUEST)