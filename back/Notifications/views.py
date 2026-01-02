# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework.permissions import AllowAny, IsAuthenticated
# from .models import FirebaseToken
# from .serializers import FirebaseTokenSerializer
# from ServiceProvider.models import MainUser
# from rest_framework import status

# class SaveFirebaseTokenView(APIView):
#     # permission_classes = [AllowAny]

#     def post(self, request):
#         userId = request.query_params.get('userId')
#         token = request.data.get("token")
        
#         if userId:
#             try:
#                 user = MainUser.objects.filter().first()
#             except MainUser.DoesNotExist:
#                 return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)

#         if not token:
#             return Response({"error": "Token is required"}, status=status.HTTP_400_BAD_REQUEST)

#         firebase_token, created = FirebaseToken.objects.update_or_create(
#             user=user, defaults={"token": token}
#         )
#         return Response({"message": "Token saved successfully"})
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import FirebaseToken
from ServiceProvider.models import MainUser
from rest_framework import status
from SuperAdmin.models import SuperAdmin



class SaveFirebaseTokenView(APIView):
    def post(self, request):
        user_id = request.data.get("userId")
        token = request.data.get("token")
        user_type = request.data.get("userType")  # 'superAdmin' or 'mainUser'

        if not user_id or not token or not user_type:
            return Response({"error": "UserId, token, and userType are required"}, status=status.HTTP_400_BAD_REQUEST)

        if user_type == "mainUser":
            try:
                user = MainUser.objects.get(id=user_id)
                firebase_token, created = FirebaseToken.objects.update_or_create(
                    user=user, defaults={"token": token}
                )
            except MainUser.DoesNotExist:
                return Response({'error': 'MainUser not found'}, status=status.HTTP_404_NOT_FOUND)

        elif user_type == "superAdmin":
            try:
                user = SuperAdmin.objects.get(id=user_id)
                firebase_token, created = FirebaseToken.objects.update_or_create(
                    super_admin=user, defaults={"token": token}
                )
            except SuperAdmin.DoesNotExist:
                return Response({'error': 'SuperAdmin not found'}, status=status.HTTP_404_NOT_FOUND)

        else:
            return Response({"error": "Invalid userType"}, status=status.HTTP_400_BAD_REQUEST)

        return Response({"message": "Token saved successfully", "created": created})

# class SaveFirebaseTokenView(APIView):
#     # permission_classes = [AllowAny]  # Uncomment if authentication is needed

#     def post(self, request):
#         # Get the userId from request data (prefer body over query params)
#         userId = request.data.get('userId')
#         token = request.data.get("token")

#         if not userId:
#             return Response({"error": "UserId is required"}, status=status.HTTP_400_BAD_REQUEST)

#         if not token:
#             return Response({"error": "Token is required"}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             user = MainUser.objects.get(id=userId)  # Using get() instead of filter().first()
#         except MainUser.DoesNotExist:
#             return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)

#         # Save or update the Firebase token for the user
#         firebase_token, created = FirebaseToken.objects.update_or_create(
#             user=user, defaults={"token": token}
#         )

#         return Response({"message": "Token saved successfully", "created": created})
