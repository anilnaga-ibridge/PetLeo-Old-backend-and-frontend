from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from datetime import timedelta
import random
import os
from django.core.files.storage import default_storage
from django.conf import settings
from rest_framework.permissions import AllowAny
from ServiceProvider.models import MainUser
from .serializers import SendVerifyEmailServiceProviderSerializer
from utils import send_otp_via_email
from rest_framework import serializers
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed


class SendVerifyEmailServiceProviderAPIView(APIView):
    permission_classes=[AllowAny]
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
        email = request.data.get('email')
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            user_id = auth_data['user_id']
            token_data = auth_data['token_data']
            contact = auth_data['contact']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)
        if not email or not contact:
            return Response({'error': 'Email and phone number are required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Inject token-derived fields into request.data
        mutable_data = request.data.copy()
        mutable_data['contact'] = contact
        mutable_data['fullName'] = user.fullName  # Optional but useful
        request._full_data = mutable_data  # Override request.data internally for DRF serializer
        
        serializer = SendVerifyEmailServiceProviderSerializer(data=request.data)

        if serializer.is_valid():
            user = serializer.validated_data['user']
            otp = ''.join([str(random.randint(0, 9)) for _ in range(4)])
            now = timezone.now()
            expiry = now + timedelta(minutes=5)
            print(f"Generated OTP for {user.email}: {otp}")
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

