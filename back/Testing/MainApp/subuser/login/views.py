from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import SubuserLoginSerializer


class SubuserLoginAPIView(APIView):
    def post(self, request, format=None):
        serializer = SubuserLoginSerializer(data=request.data)
        if serializer.is_valid():
            subuser = serializer.validated_data['subuser']
            # token, created = Token.objects.get_or_create(user=subuser)

            return Response({
                # 'user_data': serializer.data,
                'userData': {
                        'fullname': subuser.fullname,
                        'email': subuser.email,
                        'id': subuser.id,
                        'role': subuser.role,
                        'user_role': subuser.user_role,
                        'contact': subuser.contact,
                        'is_subuser_created_password': subuser.is_subuser_created_password,
                        'avatar': subuser.avatar.url if subuser.avatar else None,
                        'mainUser_id': subuser.mainUser_id
                },
                'userAbilities': [{"action": "manage", "subject": "all"}]
            }, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)