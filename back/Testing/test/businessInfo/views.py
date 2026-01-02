import os
import random
import uuid

from django.core.files.storage import default_storage
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView
from .serializers import AllStepsUpdateSerializer
from rest_framework.permissions import AllowAny
from datetime import timedelta
from django.utils import timezone
from MainApp.models import MainUser
from MainApp.permissions import CustomLogoutPermission
from ConsumerApp.utils import send_otp_via_sms


class ServiceProviderUpdateBusinessInfo(APIView):
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request):
        id = request.query_params.get('id')

        try:
            service_provider = MainUser.objects.get(id=uuid.UUID(id))
        except MainUser.DoesNotExist:
            return Response({'error': 'ServiceProvider not found'}, status=status.HTTP_404_NOT_FOUND)

            # Handle services update
        # services_ids_str = request.data.get('services', '')
        # services_ids = [int(id.strip()) for id in services_ids_str.split(',') if id.strip().isdigit()]
        #
        # service_instances = []
        # for service_id in services_ids:
        #     try:
        #         service = Service.objects.get(id=service_id)
        #         service_instances.append(service)
        #     except Service.DoesNotExist:
        #         # Handle case where service with given ID does not exist
        #         pass  # You can log an error or handle this case as per your requirement

            # Parse services from request data
        services = request.data.get('services', '')
        if services:
            service_ids = [int(service_id.strip()) for service_id in services.split(',')]
            request.data._mutable = True
            request.data.setlist('services', service_ids)
            request.data._mutable = False

        serializer = AllStepsUpdateSerializer(service_provider, data=request.data, partial=True)

        if serializer.is_valid():
            # Update instance with validated data from serializer
            serializer.save()

            # Handle file upload if included in request
            business_docs = request.FILES.getlist('business_registration_documents')
            if business_docs:
                for doc in business_docs:
                    # Generate folder path based on user id
                    user_folder = os.path.join('Media', f'user_{service_provider.id}')
                    # Ensure the folder exists, create if not
                    os.makedirs(user_folder, exist_ok=True)

                    # Save file to user's folder
                    file_path = os.path.join(user_folder, doc.name)
                    with open(file_path, 'wb+') as destination:
                        for chunk in doc.chunks():
                            destination.write(chunk)

                    # Save file metadata to database
                    service_provider.business_registration_document_name = doc.name
                    service_provider.business_registration_document_size = doc.size
                    service_provider.business_registration_document_path = file_path
                    service_provider.is_organization_verified = True
                    service_provider.isAll_fields_verified = True
                    service_provider.current_step = 4
                    service_provider.save()

            return Response({'user_data': serializer.data}, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)