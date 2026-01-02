from rest_framework.views import APIView
from MainApp.models import Services
from .serializers import ServicesChoicesSerializer
from rest_framework.response import Response
from rest_framework import status


class ServicesForChoicesAPIView(APIView):
    def get(self, request):
        categories = Services.objects.all()
        serializer = ServicesChoicesSerializer(categories, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
