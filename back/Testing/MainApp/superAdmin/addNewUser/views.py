from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response
from ...models import MainUser
from rest_framework.permissions import AllowAny
from .serializers import AddNewUserBySuperAdminSerializer

# class AddNewUserBySuperAdminAPIView(APIView):
#     permission_classes = [AllowAny]
#
#     def post(self, request):
#         contact = request.data.get('contact')
#         contactName = request.data.get('contactName')
#         serializer = AddNewUserBySuperAdminSerializer(data=request.data)
#         if serializer.is_valid():
#             try:
#                 user = MainUser.objects.get(contact=contac)
