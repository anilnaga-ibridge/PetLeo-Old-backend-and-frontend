from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
import uuid
from rest_framework.permissions import AllowAny, IsAuthenticated
from ServiceProvider.models import MainUser
from .serializers import BusinessDetailsSerializer
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed

class BusinessDetailsAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        # id = request.query_params.get('id')
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            user_id = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)
        try:
            user = MainUser.objects.get(id=uuid.UUID(user_id))
        except MainUser.DoesNotExist:
            return Response({'message': 'User with this ID does not exist.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = BusinessDetailsSerializer(data=request.data)
        if serializer.is_valid():
            if not user.is_businessDetails_verified:
                validated_data = serializer.validated_data

                for attr, value in validated_data.items():
                    setattr(user, attr, value)

                user.is_businessDetails_verified = True
                user.current_step = 2

                if (user.is_email_verified and user.is_businessOverview_verified and
                        user.is_businessDetails_verified and user.is_documents_verified):
                    user.is_allFields_verified = True

                user.save()
                return Response({
                    'userData': BusinessDetailsSerializer(user).data,
                }, status=status.HTTP_200_OK)

            return Response({'message': 'Business details data already exists.',
                             'userData': BusinessDetailsSerializer(user).data
                             }, status=status.HTTP_409_CONFLICT)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
