from django.utils import timezone
from django.contrib.auth import login
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from Veterinary.models import Veterinarian
from .serializers import VeterinarianSetPasswordSerializer

class VeterinarianSetPasswordAPIView(APIView):
    def post(self, request, *args, **kwargs):
        serializer = VeterinarianSetPasswordSerializer(data=request.data)
        if serializer.is_valid():
            veterinarian = serializer.save()
            
            # Optional: Automatically log the veterinarian in after setting the password
            # login(request, veterinarian)
            
            return Response({
                "message": "Password set successfully. You are now logged in.",
                "user_id": veterinarian.id
            }, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
