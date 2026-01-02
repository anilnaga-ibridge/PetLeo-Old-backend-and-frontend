from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from ConsumerApp.permissions import CustomLogoutPermission
from ..models import MainUser


class LogoutView(APIView):
    permission_classes = [CustomLogoutPermission]

    def post(self, request, format=None):
        try:
            # Get the authenticated user from the request
            service_provider = request.user

            if not service_provider.is_verified:
                return Response({'error': 'User is not verified.'}, status=status.HTTP_400_BAD_REQUEST)

            service_provider.is_verified = False
            service_provider.save()

            # Blacklist all outstanding tokens for the user
            refresh_token = request.data.get(
                'refresh_token')  # Assuming you're sending the refresh token in the request
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()

            return Response({'message': 'Logout successful. User is now unverified.'}, status=status.HTTP_200_OK)
        except MainUser.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)