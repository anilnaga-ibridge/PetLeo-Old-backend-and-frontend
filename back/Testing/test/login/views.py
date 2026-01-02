from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.authtoken.models import Token
from .serializers import LoginSerializer, ServiceSerializer
from MainApp.models import MainUser


class LoginAPIView(APIView):
    def post(self, request, format=None):
        serializer = LoginSerializer(data=request.data)

        if serializer.is_valid():
            service_provider = serializer.validated_data['service_provider']

            return Response({
                # 'user_data': serializer.data,
                'userData': {
                        'fullname': service_provider.fullname,
                        'age': service_provider.age,
                        'gender': service_provider.gender,
                        'email': service_provider.email,
                        'id': service_provider.id,
                        'role': service_provider.role,
                        'user_role': service_provider.user_role,
                        'contact': service_provider.contact,
                        'is_verified': service_provider.is_verified,
                        # 'token': service_provider.token,
                        'services': ServiceSerializer(service_provider.services.all(), many=True).data,
                        'is_media_verified': service_provider.is_media_verified,
                        'is_organization_verified': service_provider.is_organization_verified,
                        'id_card_front': service_provider.id_card_front.url if service_provider.id_card_front else None,
                        'id_card_back': service_provider.id_card_back.url if service_provider.id_card_back else None,
                        'organization_name': service_provider.organization_name,
                        'organization_type': service_provider.organization_type,
                        'id_card_front_name': service_provider.id_card_front_name,
                        'id_card_front_size': service_provider.id_card_front_size,
                        'id_card_back_name': service_provider.id_card_back_name,
                        'id_card_back_size': service_provider.id_card_back_size,
                        'business_registration_document': service_provider.business_registration_document.url if service_provider.business_registration_document else None,
                        'business_registration_document_name': service_provider.business_registration_document_name,
                        'business_registration_document_size': service_provider.business_registration_document_size,
                        'address': service_provider.address,
                        'pincode': service_provider.pincode,
                        'landmark': service_provider.landmark,
                        'state': service_provider.state,
                        'city': service_provider.city,
                        'current_step': service_provider.current_step,
                        # 'form_data': service_provider.form_data,
                },
                'userAbilities': [{"action": "manage", "subject": "all"}]
            }, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

