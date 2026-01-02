import os
import random
import uuid

from django.conf import settings
from django.core.files.storage import default_storage
from django.http import Http404
from django.shortcuts import get_object_or_404
from rest_framework.decorators import action
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny

# from ServiceProviderApp.models import user_directory_path
from .serializers import AllStepsUpdateSerializer, MediaUploadSerializer
from ServiceProvider.models import MainUser


class MediaUploadView(APIView):
    permission_classes = [AllowAny]  # Adjust as needed
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request, *args, **kwargs):
        id = request.query_params.get('id')
        try:
            service_provider = MainUser.objects.get(id=uuid.UUID(id))
        except MainUser.DoesNotExist:
            return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = MediaUploadSerializer(service_provider, data=request.data, partial=True)

        if serializer.is_valid():
            def save_file_details(file_field, file):
                user_folder = os.path.join(settings.MEDIA_ROOT, f'user_{service_provider.id}')
                print('Attempting to create user folder:', user_folder)

                # Ensure the folder exists, create if not
                try:
                    os.makedirs(user_folder, exist_ok=True)
                    print(f"Successfully created or confirmed existence of the directory: {user_folder}")
                except Exception as e:
                    print(f"Error creating directory {user_folder}: {e}")

                file_path = os.path.join(user_folder, file.name)
                print('Attempting to save file to:', file_path)

                file_path = default_storage.save(file_path, file)
                file_url = default_storage.url(file_path)
                file_details = {
                    "name": file.name,
                    "size": file.size,  # File size in bytes
                    "path": file_url,
                }
                return file_details, file_path

            if 'id_card_front' in request.FILES:
                file = request.FILES['id_card_front']
                file_details, file_path = save_file_details(service_provider.id_card_front, file)
                service_provider.id_card_front_name = file_details['name']
                service_provider.id_card_front_size = file_details['size']
                service_provider.id_card_front = file_path


            if 'id_card_back' in request.FILES:
                file = request.FILES['id_card_back']
                file_details, file_path = save_file_details(service_provider.id_card_back, file)
                service_provider.id_card_back_name = file_details['name']
                service_provider.id_card_back_size = file_details['size']
                service_provider.id_card_back = file_path

            service_provider.is_media_verified = True
            service_provider.current_step = 3
            service_provider.save()

            return Response({"message": "Files uploaded successfully"}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

