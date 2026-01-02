from django.contrib.auth.hashers import check_password
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from Veterinary.models import Veterinarian
from Veterinary.Login.serializers import VeterinarianLoginSerializer

class VeterinarianLoginAPIView(APIView):
    def post(self, request, *args, **kwargs):
        serializer = VeterinarianLoginSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            password = serializer.validated_data['password']

            try:
                veterinarian = Veterinarian.objects.get(email=email, is_password_created=True, blocked=False)

                if not check_password(password, veterinarian.password):
                    return Response({"error": "Invalid email or password."}, status=status.HTTP_400_BAD_REQUEST)

                # Generate JWT tokens
                refresh = RefreshToken.for_user(veterinarian)
                access_token = str(refresh.access_token)

                return Response({
                    "message": "Login successful.",
                    "access_token": access_token,
                    "refresh_token": str(refresh),
                    "userData": {
                        "id": str(veterinarian.id),
                        "fullName": veterinarian.fullName,
                        "email": veterinarian.email,
                        "contact": veterinarian.contact,
                        "user_role": veterinarian.user_role,
                        "role": veterinarian.role,
                    },
                    "userAbilities": [{"action": "manage", "subject": "all"}]
                }, status=status.HTTP_200_OK)

            except Veterinarian.DoesNotExist:
                return Response({"error": "Invalid email or password."}, status=status.HTTP_400_BAD_REQUEST)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
