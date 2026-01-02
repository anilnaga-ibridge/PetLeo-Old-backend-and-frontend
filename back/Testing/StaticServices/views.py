from rest_framework.views import APIView
from StaticServices.models import Services, ChildServices
from .serializers import ServicesChoicesSerializer, ServicesSerializer
from rest_framework.response import Response
from rest_framework import status
from back.auth.permissions.custom_permissions import AllowSuperAdminOrAuthenticated

class ServicesForChoicesAPIView(APIView):
    allow_superadmin_unauthenticated = True
    permission_classes = [AllowSuperAdminOrAuthenticated]
    
    def post(self, request):
        services = Services.objects.all()
        serializer = ServicesChoicesSerializer(services, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class FetchAllServicesAPIView(APIView):
    allow_superadmin_unauthenticated = True
    permission_classes = [AllowSuperAdminOrAuthenticated]

    def post(self, request):
        services = Services.objects.all()
        serializer = ServicesChoicesSerializer(services, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

#1
# class FetchAllServicesAPIView(APIView):
#     allow_superadmin_unauthenticated = True
#     permission_classes = [AllowSuperAdminOrAuthenticated]
#     cache_timeout = 60 * 15  # 15 minutes4
    
#     def get(self, request):
#         try:
#             # Fetch all services with related child services
#             services = Services.objects.prefetch_related('permissions').all()
#             serializer = ServicesSerializer(services, many=True)

#             # Return the serialized data
#             return Response({"services": serializer.data}, status=status.HTTP_200_OK)

#         except Exception as e:
#             # Error handling
#             return Response({"error": f"An error occurred: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)