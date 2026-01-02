from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from MainApp.models import ServiceProvider
from rest_framework_simplejwt.tokens import RefreshToken


def create_jwt_token(user):
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }


class TokenObtainView(APIView):
    permission_classes = []  # Adjust as needed

    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')

        try:
            user = ServiceProvider.objects.get(email=email)
        except ServiceProvider.DoesNotExist:
            return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)

        user = authenticate(request, email=email, password=password)
        if user is not None:
            tokens = create_jwt_token(user)
            return Response(tokens, status=status.HTTP_200_OK)
        else:
            return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)
