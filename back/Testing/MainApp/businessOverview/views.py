import uuid

from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView
from .serializers import BusinessOverviewSerializer
from ..models import MainUser


class BusinessOverviewAPIView(APIView):
    def post(self, request, format=None):
        user_id = request.query_params.get('id')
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
