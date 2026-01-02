from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from .serializers import AfterLaunchSerializer
from MainApp.models import MainUser
from rest_framework.permissions import AllowAny


class AfterLaunchAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, format=None):
        serializer = AfterLaunchSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        contact = serializer.validated_data.get('contact')
        existing_user = MainUser.objects.filter(contact=contact).first()

        # if existing_user:
        #     return Response({'user_data': serializer.data}, status=status.HTTP_200_OK)
        # return Response({'user_data': serializer.data}, status=status.HTTP_201_CREATED)
        if not existing_user:
            return Response({
                'user_data': serializer.data,
                'userAbilities': [{"action": "manage", "subject": "all"}]
            }, status=status.HTTP_201_CREATED)
        else:
            response_serializer = AfterLaunchSerializer(existing_user)
            if existing_user.is_verified:
                return Response({
                    'user_data': response_serializer.data,
                    'userAbilities': [{"action": "manage", "subject": "all"}]
                }, status=status.HTTP_200_OK)
            else:
                return Response({
                    'user_data': response_serializer.data,
                    'userAbilities': [{"action": "manage", "subject": "all"}]
                }, status=status.HTTP_200_OK)
