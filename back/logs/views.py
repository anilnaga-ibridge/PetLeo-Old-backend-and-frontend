# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework import status
# from pymongo import MongoClient
# from django.conf import settings
# from .serializers import UserSerializer

# def get_mongo_client():
#     client = MongoClient(
#         host=settings.MONGO_CONFIG['HOST'],
#         port=settings.MONGO_CONFIG['PORT'],
#         username=settings.MONGO_CONFIG.get('USERNAME'),
#         password=settings.MONGO_CONFIG.get('PASSWORD'),
#         authSource=settings.MONGO_CONFIG.get('AUTH_SOURCE')
#     )
#     return client[settings.MONGO_CONFIG['DB_NAME']]


# class SaveUserAPIView(APIView):
#     def post(self, request):
#         serializer = UserSerializer(data=request.data)

#         # Validate request data
#         if serializer.is_valid():
#             validated_data = serializer.validated_data
#             username = validated_data['username']
#             password = validated_data['password']

#             try:
#                 # Connect to MongoDB
#                 db = get_mongo_client()
#                 users_collection = db['users']

#                 # Insert user into MongoDB
#                 users_collection.insert_one({
#                     "username": username,
#                     "password": password  # Hash the password in a real application
#                 })

#                 return Response({"message": "User saved successfully."}, status=status.HTTP_201_CREATED)
#             except Exception as e:
#                 return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
#         else:
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from pymongo import MongoClient
# from django.conf import settings
from conf import settings
from .serializers import UserSerializer
from ServiceProvider.models import MainUser  # Import your MainUser model
from django.core.exceptions import ObjectDoesNotExist
from bson import Binary

def get_mongo_client():
    client = MongoClient(
        host=settings.MONGO_CONFIG['HOST'],
        port=settings.MONGO_CONFIG['PORT'],
        username=settings.MONGO_CONFIG.get('USERNAME'),
        password=settings.MONGO_CONFIG.get('PASSWORD'),
        authSource=settings.MONGO_CONFIG.get('AUTH_SOURCE')
    )
    return client[settings.MONGO_CONFIG['DB_NAME']]


class SaveUserAPIView(APIView):
    def post(self, request):
        serializer = UserSerializer(data=request.data)

        # Validate request data
        if serializer.is_valid():
            validated_data = serializer.validated_data
            username = validated_data['username']
            password = validated_data['password']

            try:
                # Fetch the existing user from PostgreSQL
                user = MainUser.objects.get(username=username)
                user_id = Binary.from_uuid(user.id)

                # Connect to MongoDB
                db = get_mongo_client()
                users_collection = db['users']

                # Insert user into MongoDB with the existing user_id
                users_collection.insert_one({
                    "user_id": user_id,  # Use the existing user_id from PostgreSQL
                    "username": username,
                    "password": password  # Hash the password in a real application
                })

                return Response({"message": "User saved successfully."}, status=status.HTTP_201_CREATED)
            except ObjectDoesNotExist:
                return Response({"error": "User not found in PostgreSQL."}, status=status.HTTP_404_NOT_FOUND)
            except Exception as e:
                return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
