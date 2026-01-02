from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from rest_framework import status, views
from rest_framework.response import Response

from ServiceProvider.models import MainUser
from .serializers import TrainingServiceFacilitySerializer, SuperAdminSerializer
from Training.models import TrainingServiceFacility
from SuperAdmin.models import SuperAdmin
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed


class AddTrainingServiceAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            main_user_id = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)
        # Log incoming data for debugging

        # Extract `userId` from query parameters
        # main_user_id = request.query_params.get('userId')

        if not main_user_id:
            return Response(
                {'error': 'User ID is required in query parameters.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Fetch MainUser instance
        try:
            user = MainUser.objects.get(id=main_user_id)
        except MainUser.DoesNotExist:
            return Response(
                {'error': 'User ID not found in MainUser table.'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Pass the user context to the serializer
        serializer = TrainingServiceFacilitySerializer(data=request.data, context={'user': user})

        # Validate serializer
        if serializer.is_valid():
            service_name = serializer.validated_data.get('serviceName')

            # Check for duplicate service name
            if TrainingServiceFacility.objects.filter(serviceName=service_name).exists():
                return Response(
                    {'error': 'A service with this name already exists.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Save the training service
            training_service = serializer.save()

            # Prepare response data
            response_data = serializer.data
            return Response(response_data, status=status.HTTP_201_CREATED)

        # Handle serializer validation errors
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateTrainingServiceAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        facility_id = request.query_params.get('id')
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

        # Fetch the training service facility using the provided ID
        try:
            facility = TrainingServiceFacility.objects.get(pk=facility_id, user=user)
        except TrainingServiceFacility.DoesNotExist:
            return Response({'error': 'Training service facility not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Initialize the serializer with the existing facility data and request data for updates
        serializer = TrainingServiceFacilitySerializer(facility, data=request.data, partial=True,
                                                       context={'user': user})

        if serializer.is_valid():
            serializer.save()
            # Attempt to fetch the `superAdmin` from validated data, if provided
            # superAdmin_instance = None
            # if 'superAdmin' in serializer.validated_data:
            #     superAdmin_id = serializer.validated_data.get('superAdmin').id
            #     try:
            #         superAdmin_instance = SuperAdmin.objects.get(id=superAdmin_id)
            #     except SuperAdmin.DoesNotExist:
            #         return Response({'error': 'SuperAdmin not found.'}, status=status.HTTP_404_NOT_FOUND)

            # Save the updated facility data with the associated superAdmin if present
            # updated_facility = serializer.save(superAdmin=superAdmin_instance)

            # Serialize the updated superAdmin data
            # superAdmin_serializer = SuperAdminSerializer(
            #     updated_facility.employee) if updated_facility.employee else None

            # Include the serialized superAdmin data in the response if available
            response_data = serializer.data
            # if superAdmin_serializer:
            #     response_data['superAdminData'] = superAdmin_serializer.data

            return Response(response_data, status=status.HTTP_200_OK)

        # Return validation errors if the serializer is not valid
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteTrainingServiceAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        id = request.query_params.get('id')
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
        try:
            facility = TrainingServiceFacility.objects.get(pk=id, user=user)
        except TrainingServiceFacility.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        facility.delete()
        return Response({'error': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class FetchAllTrainingServicesAPIView(APIView):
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
        page_size = int(request.data.get('page_size', -1))
        page = int(request.data.get('page', 1))

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        # Retrieve all training service facilities ordered by creation date
        facilities = TrainingServiceFacility.objects.filter(user=user).order_by('-createdAt')
        facility_data = TrainingServiceFacilitySerializer(facilities, many=True, context={'user': user})
        response_data = facility_data.data
        # Check if any facilities were found
        if not facilities.exists():
            return Response(
                {'error': 'No training service facilities found.'},
                status=status.HTTP_204_NO_CONTENT
            )

        if page_size == -1:
            return Response({
                'facilities': response_data,
                'total_count': facilities.count(),
                'page': 1,
                'page_size': 1

            }, status=status.HTTP_200_OK)

        paginator = Paginator(facilities, page_size)
        total_count = paginator.count
        try:
            paginated_facilities = paginator.page(page)
        except PageNotAnInteger:
            paginated_facilities = paginator.page(1)
        except EmptyPage:
            paginated_facilities = paginator.page(paginator.num_pages)

        paginated_facilities_serializer = TrainingServiceFacilitySerializer(paginated_facilities, many=True, context={'user': user})
        paginated_facilities_data = paginated_facilities_serializer.data

        return Response({
            'facilities': paginated_facilities_data,
            'total_count': total_count,
            'page': page,
            'page_size': paginator.num_pages
        }, status=status.HTTP_200_OK)


class FetchTrainingServiceByIdAPIView(APIView):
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
        # Expect 'id' to be provided in the request query parameters for POST requests
        facility_id = request.query_params.get('id')
        # mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        if not facility_id:
            return Response({'error': 'ID not provided.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Fetch the grooming service by its primary key
            facility = TrainingServiceFacility.objects.get(pk=facility_id, user=user)
        except TrainingServiceFacility.DoesNotExist:
            return Response({'error': 'facility Not found.'}, status=status.HTTP_204_NO_CONTENT)

        # Serialize the grooming service
        facility_data = TrainingServiceFacilitySerializer(facility, context={'user': user}).data

        # Fetch the related category and subcategories if they exist
        try:
            super_admin = facility.superAadmin
            superAdmin_data = SuperAdminSerializer(super_admin).data

            # Include subcategory data within category data
            superAdmin_data['superAdminData'] = superAdmin_data
        except SuperAdmin.DoesNotExist:
            # Handle if the category is not found
            facility_data['categoryData'] = None

        return Response(facility_data, status=status.HTTP_200_OK)


class SwitchTrainingServiceStatusAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        # Extracting the 'id' and 'status' from the request data
        facility_id = request.data.get('id')
        facility_status = request.data.get('status')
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

        if not facility_id:
            return Response({'error': 'ID not provided.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Fetch the grooming service by its primary key
            facility = TrainingServiceFacility.objects.get(pk=facility_id, user=user)
        except TrainingServiceFacility.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Updating the status of the facility
        if facility_status is not None:
            facility.status = facility_status
            facility.save(update_fields=['status'])

            # Serialize the updated facility to return the latest state
            serializer = TrainingServiceFacilitySerializer(facility, context={'user': user})
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Status not provided.'}, status=status.HTTP_400_BAD_REQUEST)


class UpdateTrainingServiceStaffAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request, format=None):
        # Get the primary key from query parameters
        pk = request.query_params.get('pk')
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
        if not pk:
            return Response({"error": "pk is required in query parameters."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Retrieve the TrainingServiceList object by pk
            training_service = TrainingServiceFacility.objects.get(pk=pk, user=user)
        except TrainingServiceFacility.DoesNotExist:
            return Response({"error": "Training service not found."}, status=status.HTTP_404_NOT_FOUND)

        # Initialize the serializer with the partial update data
        serializer = TrainingServiceFacilitySerializer(training_service, data=request.data, partial=True,
                                                       context={'user': user})

        # Validate and save the data if it's valid
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        # Return errors if the serializer is invalid
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateServiceDurationAPIView(views.APIView):
    permission_classes=[AllowAny]

    def post(self, request, ):
        pk = request.query_params.get('pk')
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
        try:
            # Fetch the object based on the provided primary key (pk)
            training_service = TrainingServiceFacility.objects.get(pk=pk, user=user)
        except TrainingServiceFacility.DoesNotExist:
            return Response({'error': 'Training service not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Ensure the serviceDuration is a dictionary
        if not isinstance(training_service.serviceDuration, dict):
            training_service.serviceDuration = {}

        # Retrieve the new key-value pairs from the request data
        new_data = request.data.get('serviceDuration', {})
        if not isinstance(new_data, dict):
            return Response({'error': 'serviceDuration must be a dictionary.'}, status=status.HTTP_400_BAD_REQUEST)

        # Update the existing serviceDuration with the new key-value pairs
        training_service.serviceDuration.update(new_data)
        training_service.save()

        # Return the updated object as a response
        serializer = TrainingServiceFacilitySerializer(training_service, context={'user': user})
        return Response(serializer.data, status=status.HTTP_200_OK)


# class FetchAllTrainingServicesAPIView(APIView):
#     def post(self, request):
#         mainUserId = request.query_params.get('userId')
#         if not mainUserId:
#             return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)
#
#         try:
#             user = MainUser.objects.get(id=mainUserId)
#         except MainUser.DoesNotExist:
#             return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
#         try:
#             # Retrieve all training service facilities ordered by creation date
#             facilities = TrainingServiceFacility.objects.filter(user=user).order_by('-createdAt')
#
#             # Check if any facilities were found
#             if not facilities.exists():
#                 print("No training service facilities found.")
#                 return Response(
#                     {'error': 'No training service facilities found.'},
#                     status=status.HTTP_204_NO_CONTENT
#                 )
#
#             response_data = []
#
#             for facility in facilities:
#                 # Serialize each training service facility
#                 facility_data = TrainingServiceFacilitySerializer(facility, context={'user': user}).data
#
#                 # Debugging: Print facility and employee details
#                 # print(
#                 #     f"Facility ID: {facility.id}, Employee ID: {facility.employee.id if facility.employee else 'No Employee'}")
#
#                 # Retrieve the employee (superAdmin) associated with the training service
#                 # superAdmin = facility.employee
#
#                 # if superAdmin:
#                 #     # Debugging: Print SuperAdmin details before serialization
#                 #     print(f"SuperAdmin Data: {superAdmin}")
#                 #
#                 #     # Serialize the SuperAdmin data
#                 #     superAdmin_data = SuperAdminSerializer(superAdmin).data
#                 #
#                 #     # Debugging: Check serialized data
#                 #     print(f"Serialized SuperAdmin Data: {superAdmin_data}")
#                 #
#                 #     facility_data['superAdminData'] = superAdmin_data
#                 # else:
#                 #     # Handle cases where the SuperAdmin data might not be found
#                 #     facility_data['superAdminData'] = None
#
#                 # Append the combined data to the response
#                 response_data.append(facility_data)
#
#             return Response(response_data, status=status.HTTP_200_OK)
#
#         except Exception as e:
#             # Log any unexpected errors and return a 500 response
#             print(f"Error fetching training service facilities: {str(e)}")
#             return Response(
#                 {'error': 'An error occurred while fetching training service facilities.'},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )
