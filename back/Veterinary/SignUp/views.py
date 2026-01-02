from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from Veterinary.models import Veterinarian
from Veterinary.SignUp.serializers import VeterinarianSignupSerializer
from rest_framework_simplejwt.tokens import RefreshToken


class VeterinarianSignupAPIView(APIView):
    def post(self, request):
        email = request.data.get('email')
        contact_number = request.data.get('contact')
        password = request.data.get('password')
        role = request.data.get('role')

        if Veterinarian.objects.filter(email=email).exists():
            return Response({'error': 'Email already exists.'}, status=status.HTTP_400_BAD_REQUEST)

        if Veterinarian.objects.filter(contact=contact_number).exists():
            return Response({'error': 'Contact number already exists.'}, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = VeterinarianSignupSerializer(data=request.data)
        if serializer.is_valid():
            vet = serializer.save()
            vet.set_password(password)
            vet.is_password_created = True
            vet.save()
            return Response({'message': 'Signup successful.'}, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
