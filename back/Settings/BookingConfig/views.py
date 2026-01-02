from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated

from ServiceProvider.models import MainUser
from Settings.models import BookingConfiguration
from Settings.BookingConfig.serializers import BookingConfigSerializer
from Boarding.models import Boarder
from Daycare.models import DaycareTaker
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed


class AddNewBookingConfigAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            mainUserId = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)
        # mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = BookingConfigSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class BookingConfigUpdateOrCreateView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        petDaycareAmountPerDay = request.data.get('petDaycareAmountPerDay')
        full_data = request.data.get('fullData')
        # mainUserId = request.query_params.get('userId')
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            mainUserId = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)
        
        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        response_data = []

        # Fetch the existing booking configuration (use .first() to get a single instance)
        bookingConfig = BookingConfiguration.objects.filter(user=user)

        if bookingConfig:
            # Update the existing booking configuration
            serializer = BookingConfigSerializer(bookingConfig.first(), data=request.data, partial=True, context={'user': user})
            if serializer.is_valid():
                updated_instance = serializer.save()
        
                # Update boarder(s)
                Boarder.objects.filter(user=user).update(oneDayPrice=updated_instance)
                response_data.append(serializer.data)
                
                DaycareTaker.objects.filter(user=user).update(oneDayPrice=updated_instance)
                response_data.append(serializer.data)
                
                return Response(response_data, status=status.HTTP_200_OK)
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            # Create a new booking configuration if none exists
            if not full_data:
                return Response({'error': 'fullData is required for creating a new booking configuration.'},
                                status=status.HTTP_400_BAD_REQUEST)

            # Check if full_data contains the required fields

            serializer = BookingConfigSerializer(data=full_data, context={'user': user})
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class FetchBookingConfigurationAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        # mainUserId = request.query_params.get('userId')
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            mainUserId = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            # Fetch the existing booking configuration
            booking_config = BookingConfiguration.objects.filter(user=user).first()  # Assuming there's only one configuration

            # if not booking_config:
            #     return Response({"error": "Booking configuration not found."}, status=status.HTTP_404_NOT_FOUND)

            # Serialize the data
            serializer = BookingConfigSerializer(booking_config, context={'user': user})
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
