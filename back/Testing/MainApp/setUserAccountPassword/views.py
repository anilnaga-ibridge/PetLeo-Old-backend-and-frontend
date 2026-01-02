import os
import random
import uuid

from django.core.files.storage import default_storage
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView
from .serializers import SetPasswordSerializer
from rest_framework.permissions import AllowAny
from datetime import timedelta
from django.utils import timezone
from ..models import MainUser


class SetPasswordView(APIView):
    def post(self, request):
        id = request.query_params.get('id')

        try:
            service_provider = MainUser.objects.get(id=uuid.UUID(id))

        except MainUser.DoesNotExist:
            return Response({'error': 'ServiceProvider not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = SetPasswordSerializer(service_provider, data=request.data, partial=True)
        if serializer.is_valid():
            service_provider.current_step = 5

            serializer.save()

            return Response({'user_data': serializer.data}, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
