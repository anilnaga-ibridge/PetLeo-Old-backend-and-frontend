from django.contrib.auth.models import User
from django.core.mail import send_mail
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode

from conf import settings
from ServiceProvider.models import MainUser


class ResetPasswordAPIView(APIView):
    def post(self, request, format=None):
        contact = request.data.get('contact')
        password = request.data.get('newPassword')
        email = request.data.get('email')
            
        if contact and email:
            try:
                user = MainUser.objects.get(contact=contact, email=email)
            except MainUser.DoesNotExist:
                user = None
            if user:
                if password:
                    # Set new password
                    user.set_password(password)
                    user.save()

                    # Send email notification
                    # send_mail(
                    #     'Password Reset Successful',
                    #     'Your password has been successfully Reset.',
                    #     settings.EMAIL_HOST_USER,
                    #     [email],
                    #     fail_silently=False,
                    # )

                    return Response({'message': 'Password reset successfully'}, status=status.HTTP_200_OK)
                else:
                    return Response({'error': 'Password is required'}, status=status.HTTP_400_BAD_REQUEST)
            else:
                return Response({'error': 'Invalid contact'}, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({'error': 'Email is required'}, status=status.HTTP_400_BAD_REQUEST)
