# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework import status
# from django.utils import timezone
# from datetime import timedelta
# import random
# import os
# from django.core.files.storage import default_storage
# from django.conf import settings
# from ..models import MainUser
# from .serializers import SendVerifyEmailServiceProviderSerializer
# from ..utils import send_otp_via_email
# from rest_framework import serializers
#
#
# class SendVerifyEmailServiceProviderAPIView(APIView):
#     def save_avatar(self, user, avatar):
#         user_folder = os.path.join(settings.MEDIA_ROOT, f'user_{user.id}')
#
#         try:
#             os.makedirs(user_folder, exist_ok=True)
#         except Exception as e:
#             raise serializers.ValidationError(f"Error creating directory {user_folder}: {e}")
#
#         file_name = f"avatar_{avatar.name}"
#         file_path = os.path.join(user_folder, file_name)
#
#         saved_path = default_storage.save(file_path, avatar)
#         file_url = default_storage.url(saved_path)
#
#         file_size_mb = round(avatar.size / (1024 * 1024), 2)
#
#         file_details = {
#             "name": avatar.name,
#             "size": f"{file_size_mb} MB",
#             "path": file_url,
#         }
#
#         return file_details, saved_path
#
#     def post(self, request, format=None):
#         print('request.data:', request.data)
#         serializer = SendVerifyEmailServiceProviderSerializer(data=request.data)
#         print('serializer:', serializer)
#         print('serializer.is_valid():', serializer.is_valid())
#         print('serializer.errors:', serializer.errors)
#
#         if serializer.is_valid():
#             user = serializer.validated_data['user']
#             user_data = SendVerifyEmailServiceProviderSerializer(user).data
#
#             # Save the avatar image
#             avatar = serializer.validated_data['avatar']
#             avatar_details, avatar_path = self.save_avatar(user, avatar)
#             user.avatar = avatar_path
#             user.avatar_size = avatar_details['size']
#             user.save()
#
#             # If the user is already verified and email is not verified, generate a new OTP
#             if user.is_verified and not user.is_email_verified:
#                 otp = ''.join([str(random.randint(0, 9)) for _ in range(4)])
#                 now = timezone.now()
#                 expiry = now + timedelta(minutes=5)
#
#                 user.otp = otp
#                 user.otp_created_at = now
#                 user.otp_expiry = expiry
#                 user.current_step = 1
#                 user.save()
#
#                 # Send the OTP email
#                 # send_otp_via_email(user, otp)
#
#                 return Response({
#                     'userData': user_data,
#                     'userAbilities': [{'action': 'manage', 'subject': 'all'}]
#                 }, status=status.HTTP_200_OK)
#
#             # If user is verified and email is already verified
#             if user.is_verified and user.is_email_verified:
#                 return Response({'message': 'User email already verified.'}, status=status.HTTP_400_BAD_REQUEST)
#
#             # If the user is not verified
#             return Response({
#                 'userData': user_data,
#                 'userAbilities': [{'action': 'manage', 'subject': 'all'}]
#             }, status=status.HTTP_201_CREATED)
#
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from datetime import timedelta
import random
import os
from django.core.files.storage import default_storage
from django.conf import settings
from ..models import MainUser, Subuser
from .serializers import SendVerifyEmailServiceProviderSerializer
from ..utils import send_otp_via_email
from rest_framework import serializers


class SendVerifyEmailServiceProviderAPIView(APIView):
    def save_avatar(self, user, avatar):
        user_folder = os.path.join(settings.MEDIA_ROOT, f'user_{user.id}')

        try:
            os.makedirs(user_folder, exist_ok=True)
        except Exception as e:
            raise serializers.ValidationError(f"Error creating directory {user_folder}: {e}")

        file_name = f"avatar_{avatar.name}"
        file_path = os.path.join(user_folder, file_name)

        saved_path = default_storage.save(file_path, avatar)
        file_url = default_storage.url(saved_path)

        file_size_mb = round(avatar.size / (1024 * 1024), 2)

        file_details = {
            "name": avatar.name,
            "size": f"{file_size_mb} MB",
            "path": file_url,
        }

        return file_details, saved_path

    def post(self, request, format=None):
        serializer = SendVerifyEmailServiceProviderSerializer(data=request.data)

        email = request.data.get('email')
        contact = request.data.get('contact')

        if not email or not contact:
            return Response({'error': 'Email and phone number are required'}, status=status.HTTP_400_BAD_REQUEST)

        if Subuser.objects.filter(email=email).exists() or MainUser.objects.filter(email=email).exists():
            return Response({'error': 'Email already exists.'}, status=status.HTTP_406_NOT_ACCEPTABLE)

        if serializer.is_valid():
            user = serializer.validated_data['user']
            avatar = request.data.get('avatar')

            if avatar:
                avatar_details, avatar_path = self.save_avatar(user, avatar)
                user.avatar = avatar_path
                user.avatar_size = avatar_details['size']

            otp = ''.join([str(random.randint(0, 9)) for _ in range(4)])
            now = timezone.now()
            expiry = now + timedelta(minutes=5)

            user.otp = otp
            user.otp_created_at = now
            user.otp_expiry = expiry
            user.current_step = 1
            user.save()

            # send_otp_via_email(user, otp)

            return Response({
                'message': 'OTP sent. Please verify your email.',
            }, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

