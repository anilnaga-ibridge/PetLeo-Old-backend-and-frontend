import os
import random
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from ServiceProvider.models import MainUser
from utils import send_otp_via_sms
from SuperAdmin.models import SuperAdmin


class ForgotPasswordAPIView(APIView):
    def post(self, request, format=None):
        contact = request.data.get('contact')
        
        if not contact:
            return Response({'error': 'Contact number is required.'}, status=status.HTTP_400_BAD_REQUEST)

        # Check for user and super admin existence
        try:
            user = MainUser.objects.get(contact=contact)
        except MainUser.DoesNotExist:
            return Response({'error': 'No user found with the provided mobile number. Please try a different mobile number.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            super_admin = SuperAdmin.objects.get(contact=contact)
        except SuperAdmin.DoesNotExist:
            return Response({'error': 'No super admin found with the provided mobile number. Please try a different mobile number.'}, status=status.HTTP_404_NOT_FOUND)

        # Clear existing OTPs if present
        if super_admin.otp:
            super_admin.otp = None
            super_admin.save()

        if user.otp:
            user.otp = None
            user.save()

        # Generate new OTP
        otp = ''.join([str(random.randint(0, 9)) for _ in range(4)])
        user.otp = otp
        user.save()

        # Uncomment and implement the function for sending OTP via SMS
        # send_otp_via_sms(contact, otp)

        return Response({'message': 'OTP has been sent to the provided contact number.'}, status=status.HTTP_200_OK)