from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response

from ServiceProvider.models import MainUser
from .serializers import ServiceFacilitySerializer
from Boarding.models import ServiceFacility
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed


class AddServiceFacilityAPIView(APIView):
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

        serializer = ServiceFacilitySerializer(data=request.data, context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response({'facilityData': serializer.data}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateServiceFacilityAPIView(APIView):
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
        facilityId = request.query_params.get('facilityId')
        
        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            facility = ServiceFacility.objects.get(pk=facilityId, user=user)
        except ServiceFacility.DoesNotExist:
            return Response({'error': 'Service facility Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = ServiceFacilitySerializer(facility, data=request.data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteServiceFacilityAPIView(APIView):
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
        id = request.data.get('facilityId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            facility = ServiceFacility.objects.get(pk=id, user=user)
        except ServiceFacility.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        facility.delete()
        return Response({'message': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class FetchAllServiceFacilitiesAPIView(APIView):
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
        # status_filter = request.data.get('status')
        page_size = int(request.data.get('page_size', -1))
        page = int(request.data.get('page', 1))
        search_query = request.data.get('q', '').strip().lower()
        options = request.data.get('options', {})

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        filters = Q()

        if search_query:
            filters &= (
                Q(name__icontains=search_query) |
                Q(description__icontains=search_query)
            )

        # user_serializer = MainUserSerializer(user)
        facilities = ServiceFacility.objects.filter(filters).order_by('-createdAt')
        serializer = ServiceFacilitySerializer(facilities, many=True, context={'user': user})
        if page_size == -1:
            facility_serializer_data = serializer.data
            return Response({
                'facilities': facility_serializer_data,
                'total_count': facilities.count(),
                'page': 1,
                'pages': 1
            }, status=status.HTTP_200_OK)

        paginator = Paginator(facilities, page_size)
        total_count = paginator.count
        try:
            paginator_facilities = paginator.page(page)
        except PageNotAnInteger:
            paginator_facilities = paginator.page(1)
        except EmptyPage:
            paginator_facilities = paginator.page(paginator.num_pages)

        paginator_facilities_serializer = ServiceFacilitySerializer(paginator_facilities, many=True,  context={'user': user})
        paginator_facilities_data = paginator_facilities_serializer.data
        return Response({
            'facilities': paginator_facilities_data,
            'total_count': total_count,
            'pages': paginator.num_pages,
            'page': page
        }, status=status.HTTP_200_OK)


class FetchServiceFacilityByIdAPIView(APIView):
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
        # Expect 'id' to be provided in the request data for POST requests
        facility_id = request.query_params.get('facilityId')
        # mainUserId = request.data.get('userId')
        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        if facility_id is None:
            return Response({'error': 'ID not provided.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            facility = ServiceFacility.objects.get(pk=facility_id, user=user)
        except ServiceFacility.DoesNotExist:
            return Response({'error': 'Facility Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = ServiceFacilitySerializer(facility, context={'user': user})
        return Response(serializer.data, status=status.HTTP_200_OK)


class SwitchStatusAPIView(APIView):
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
        
        facilityId = request.data.get('facilityId')
        # mainUserId = request.query_params.get('userId')
        facilityStatus = request.data.get('status')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)


        try:
            facility = ServiceFacility.objects.get(pk=facilityId, user=user)
        except ServiceFacility.DoesNotExist:
            return Response({'error': 'Facility Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = ServiceFacilitySerializer(facility, data=request.data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

