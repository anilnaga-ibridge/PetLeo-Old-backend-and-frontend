import uuid

from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from .serializers import BusinessOverviewSerializer
from ServiceProvider.models import MainUser
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed

class BusinessOverviewAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request, format=None):
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            user_id = auth_data['user_id']
            token_data = auth_data['token_data']
            contact = auth_data['contact']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)
        
        # user_id = request.query_params.get('id')
        serializer = BusinessOverviewSerializer(data=request.data)

        if serializer.is_valid():
            business_type = serializer.data.get('business_type')
            business_category = serializer.data.get('business_category')
            business_description = serializer.data.get('business_description')

            # user = MainUser.objects.get(id=id)
            user = MainUser.objects.get(id=uuid.UUID(user_id))
            if not user:
                return Response({'message': 'User with this ID does not exits.'})

            if not user.is_businessOverview_verified:
                user.business_type = business_type
                user.business_category = business_category
                user.business_description = business_description
                user.is_businessOverview_verified = True
                user.current_step = 1
                if (user.is_email_verified and user.is_businessOverview_verified and
                        user.is_businessDetails_verified and user.is_documents_verified):
                    user.is_allFields_verified = True
                user.save()
                return Response({
                    'userData': BusinessOverviewSerializer(user).data,
                }, status=status.HTTP_200_OK)
            return Response({'message': 'Data already exists',
                             'userData': BusinessOverviewSerializer(user).data
                             }, status=status.HTTP_400_BAD_REQUEST)
        return Response({'error': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
