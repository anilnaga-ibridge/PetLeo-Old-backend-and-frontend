from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q
from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response

from ServiceProvider.models import MainUser
from .serializers import AllServiceFacilitySerializer
from CreateCategoriesForAllServices.models import Services
from SuperAdmin.models import GlobalServiceFacility
from StaticServices.serializers import ServicesChoicesSerializer


class CreateServiceFacilityAPI(APIView):
    def post(self, request):
        serviceId = request.data.get('service')
        serviceFacilityName = request.data.get('name')
        
        try:
            service = Services.objects.get(pk=serviceId)
        except Services.DoesNotExist:
            return Response({'error': 'Error fiding the service'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            serviceFacility = GlobalServiceFacility.objects.filter(Q(name__iexact=serviceFacilityName), service_id=serviceId).exists()
        except GlobalServiceFacility.DoesNotExist:
            return Response({'error': f'serviceFacility for the {service.display} already exists.'}, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = AllServiceFacilitySerializer(data=request.data)
        if serializer.is_valid():
                serializer.save()

                # # Serialize service choice data if available
                # service_choice_data_response = (
                #     ServicesChoicesSerializer(service_choice_data).data if service_choice_data else None
                # )

                return Response({
                    'serviceFacilityData': serializer.data,
                    # 'service': service_choice_data_response  # Optional: include service data if available
                }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateServiceFacilityAPIView(APIView):
    def post(self, request):
        # Fetch the ID from the query parameters
        id = request.query_params.get('id')
        serviceFacility_name = request.data.get('name')
        mainService_id = request.data.get('service')
        # mainUserId = request.query_params.get('userId')
        if not id:
            return Response({'detail': 'ID parameter is required.'}, status=status.HTTP_400_BAD_REQUEST)

        if GlobalServiceFacility.objects.filter(Q(name__iexact=serviceFacility_name), service=mainService_id).exclude(pk=id).exists():
                return Response({"error": f"A serviceFacility with the name '{serviceFacility_name}' already exists."},
                                status=status.HTTP_400_BAD_REQUEST)

        try:
            # Attempt to retrieve the serviceFacility with the provided ID
            serviceFacility = GlobalServiceFacility.objects.get(pk=id)
        except GlobalServiceFacility.DoesNotExist:
            # Return a 404 error if the serviceFacility is not found
            return Response({'error': 'serviceFacility not found.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            mainService = Services.objects.get(pk=mainService_id)
        except Services.DoesNotExist:
            return Response({'error': 'Service Not found.'})

        # Initialize the serializer with the existing serviceFacility instance
        serializer = AllServiceFacilitySerializer(serviceFacility, data=request.data, partial=True)

        # Check if the serializer is valid and save the updated instance
        if serializer.is_valid():
            serializer.save()
            return Response({'serviceFacilityData': serializer.data}, status=status.HTTP_200_OK)

        # Return validation errors if any
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteServiceFacilityAPIView(APIView):
    def post(self, request):
        id = request.query_params.get('id')
        # mainUserId = request.query_params.get('userId')

        # if not mainUserId:
        #     return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        # try:
        #     user = MainUser.objects.get(id=mainUserId)
        # except MainUser.DoesNotExist:
        #     return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
        try:
            serviceFacility = GlobalServiceFacility.objects.get(pk=id)
        except GlobalServiceFacility.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serviceFacility.delete()
        return Response({'detail': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class FetchAllServiceFacilitiesWithServicesAPIView(APIView):
    def post(self, request):
        # mainUserId = request.query_params.get('userId')
        page_size = int(request.data.get('page_size', 10))
        page = int(request.data.get('page', 1))

        # Applying filters
        filters = Q()
        # if mainUserId:
        #     filters &= Q(user_id=mainUserId)

        serviceFacilities = GlobalServiceFacility.objects.filter(filters).order_by('-createdAt')
        serializer = AllServiceFacilitySerializer(serviceFacilities, many=True)
        response_data = serializer.data
        if page_size == -1:
            serviceFacility_serializer_data = serializer.data
            for serviceFacility in response_data:
                service_id = serviceFacility.get('service')

                if service_id:
                    try:
                        service = Services.objects.get(pk=service_id)
                        service_serializer = ServicesChoicesSerializer(service)
                        serviceFacility['servicesData'] = service_serializer.data
                    except Services.DoesNotExist:
                        serviceFacility['servicesData'] = 'Service Not Found.'
            return Response({
                'facilities': serviceFacility_serializer_data,
                'total_count': serviceFacilities.count(),
                'page': 1,
                'pages': 1
            }, status=status.HTTP_200_OK)

        # Paginate boarders
        paginator = Paginator(serviceFacilities, page_size)
        total_count = paginator.count
        try:
            paginated_boarders = paginator.page(page)
        except PageNotAnInteger:
            paginated_boarders = paginator.page(1)
        except EmptyPage:
            paginated_boarders = paginator.page(paginator.num_pages)

        paginated_serviceFacility_serializer = AllServiceFacilitySerializer(paginated_boarders, many=True)
        paginated_serviceFacility_data = paginated_serviceFacility_serializer.data

        for serviceFacility in paginated_serviceFacility_data:
            service_id = serviceFacility.get('service')

            if service_id:
                try:
                    service = Services.objects.get(pk=service_id)
                    service_serializer = ServicesChoicesSerializer(service)
                    serviceFacility['servicesData'] = service_serializer.data
                except Services.DoesNotExist:
                    serviceFacility['servicesData'] = 'Service Not Found.'

        return Response({
            'facilities': paginated_serviceFacility_data,
            'total_count': total_count,
            'pages': paginator.num_pages,
            'page': page
        }, status=status.HTTP_200_OK)


class SwitchServiceFacilityStatusAPIView(APIView):
    def post(self, request):
        id = request.data.get('id')
        serviceFacilityStatus = request.data.get('status')
        # mainUserId = request.query_params.get('userId')

        # if not mainUserId:
        #     return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        # try:
        #     user = SuperAdmin.objects.get(id=mainUserId)
        # except MainUser.DoesNotExist:
        #     return Response({'error': 'User not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            serviceFacility = GlobalServiceFacility.objects.get(pk=id)
        except GlobalServiceFacility.DoesNotExist:
            return Response({'error': 'serviceFacility Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = AllServiceFacilitySerializer(serviceFacility, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class FetchServiceFacilitiesByServiceAPIView(APIView):
    def post(self, request):
        service_name = request.data.get('serviceName')
        # mainUserId = request.query_params.get('userId')

        # if not mainUserId:
        #     return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        # try:
        #     user = MainUser.objects.get(id=mainUserId)
        # except MainUser.DoesNotExist:
        #     return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        if not service_name:
            return Response({"error": "Service name is required."}, status=status.HTTP_400_BAD_REQUEST)

        # Find the service by name
        try:
            service = Services.objects.get(name=service_name)
        except Services.DoesNotExist:
            return Response({"error": "Service not found."}, status=status.HTTP_204_NO_CONTENT)

        # Fetch serviceFacilities associated with the service
        serviceFacilities = GlobalServiceFacility.objects.filter(services=service)
        if not serviceFacilities.exists():
            return Response({"error": "No serviceFacilities found for this service."}, status=status.HTTP_204_NO_CONTENT)

        # Serialize the serviceFacilities
        serializer = AllServiceFacilitySerializer(serviceFacilities, many=True)
        response_data = serializer.data

        for serviceFacility in response_data:
            service_id = serviceFacility.get('service')

            if service_id:
                try:
                    service = Services.objects.get(pk=service_id)
                    service_serializer = ServicesChoicesSerializer(service)
                    serviceFacility['servicesData'] = service_serializer.data
                except Services.DoesNotExist:
                    serviceFacility['servicesData'] = 'Service Not Found.'

        return Response(response_data, status=status.HTTP_200_OK)


class FilterAllServiceFacilitiesAPIView(APIView):
    def post(self, request):
        serviceFacility_id = request.query_params.get('serviceFacilityId')
        service_id = request.data.get('services')
        mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
        if not serviceFacility_id:
            return Response({'error': 'MainUser ID not found'}, status=status.HTTP_400_BAD_REQUEST)

        if not service_id:
            return Response({'error': 'Service Name not found'}, status=status.HTTP_400_BAD_REQUEST)

        serviceFacility_name = request.data.get('serviceFacilityName')
        # subserviceFacility_id = request.data.get('id')
        status_filter = request.data.get('status')
        page_size = int(request.data.get('page_size', 10))
        page = int(request.data.get('page', 1))
        filters = Q(id=serviceFacility_id)  # Filter by main user ID

        if serviceFacility_name:
            filters &= Q(serviceFacilityName=serviceFacility_name)
        if service_id:
            filters &= Q(services=service_id)
        if status_filter:
            filters &= Q(status=status_filter)

        serviceFacilities = GlobalServiceFacility.objects.filter(user=user).order_by('id')  # Ensure consistent order for pagination

        # Check if page_size is -1 to fetch all users
        if page_size == -1:
            serializer = AllServiceFacilitySerializer(serviceFacilities, many=True, context={'user': user})
            return Response({
                'userData': serializer.data,
                'total_count': serviceFacilities.count(),
                'page': 1,
                'pages': 1
            }, status=status.HTTP_200_OK)

        paginator = Paginator(serviceFacilities, page_size)
        total_count = paginator.count
        try:
            paginated_users = paginator.page(page)
        except PageNotAnInteger:
            paginated_users = paginator.page(1)
        except EmptyPage:
            paginated_users = paginator.page(paginator.num_pages)
        serializer = AllServiceFacilitySerializer(paginated_users, many=True, context={'user': user})
        return Response({
            'data': serializer.data,
            'total_count': total_count,
            'page': paginated_users.number,
            'pages': paginator.num_pages
        }, status=status.HTTP_200_OK)