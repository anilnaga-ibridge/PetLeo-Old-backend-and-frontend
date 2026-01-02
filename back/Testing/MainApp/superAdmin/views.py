import uuid

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from rest_framework.authtoken.models import Token
from rest_framework_simplejwt.tokens import RefreshToken

from ..models import SuperAdmin, MainUser
from .serializers import SuperAdminLoginSerializer
from rest_framework.permissions import AllowAny


class SuperAdminLoginAPIView(APIView):
    permission_classes = [AllowAny]

    def generate_user_token(self, user):
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        bearer_token = f"Bearer {access_token}"
        user.token = bearer_token
        user.save()
        return bearer_token

    def post(self, request, format=None):
        serializer = SuperAdminLoginSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            password = serializer.validated_data['password']
            # user = authenticate(request, username=email, password=password)
            user = SuperAdmin.objects.filter(email=email).first()

            if user and isinstance(user, SuperAdmin):
                token = self.generate_user_token(user)
                return Response({
                    'userData': {
                        'token': token,
                        'user_id': user.id,
                        'email': user.email,
                        'role': user.role,
                    },
                    'userAbilities': [{"action": "manage", "subject": "all"}]

                }, status=status.HTTP_200_OK)
            return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteUserBySuperAdminAPIView(APIView):
    def post(self, request):
        id = request.query_params.get('id', None)
        if id is None:
            return Response({'error': 'User ID is required in parameters'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            user = MainUser.objects.get(id=uuid.UUID(id))
            # user = User.objects.get(id=uuid.UUID(id))
            user.delete()
            # user.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        # except (ServiceProvider.DoesNotExist, User.DoesNotExist):
        except MainUser.DoesNotExist:
            return Response({'error': 'User/ServiceProvider Not found'}, status=status.HTTP_404_NOT_FOUND)