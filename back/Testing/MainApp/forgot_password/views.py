import os
import random

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.contrib.auth.tokens import default_token_generator
from django.contrib.sites.shortcuts import get_current_site
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import get_user_model
from django.core.exceptions import ObjectDoesNotExist
from ..models import MainUser
from ..utils import send_otp_via_sms


class ForgotPasswordAPIView(APIView):
    def post(self, request, format=None):

        contact = request.data.get('contact')


        if contact:
            try:
                user = MainUser.objects.get(contact=contact)
            except MainUser.DoesNotExist:
                return Response({'error': 'User with this email does not exist'}, status=status.HTTP_400_BAD_REQUEST)

            if user.otp:
                user.otp = None
                user.save()

            # Generate new OTP
            otp = ''.join([str(random.randint(0, 9)) for _ in range(4)])
            user.otp = otp
            user.save()

            send_otp_via_sms(contact, otp)

            return Response({'message': 'Password reset link sent to your email address'},
                            status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Email is required'}, status=status.HTTP_400_BAD_REQUEST)
