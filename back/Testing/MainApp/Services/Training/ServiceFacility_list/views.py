from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from rest_framework import status, views
from rest_framework.response import Response

from .serializers import TrainingServiceFacilitySerializer, SuperAdminSerializer
from MainApp.models import TrainingServiceFacility, SuperAdmin


class AddTrainingServiceAPIView(APIView):
    def post(self, request):
        serializer = TrainingServiceFacilitySerializer(data=request.data)

        if serializer.is_valid():
            service_name = serializer.validated_data['serviceName']
            superAdmin_id = serializer.validated_data['employee'].id


            # Check if a service with the same name already exists for the selected category and subcategory
            if TrainingServiceFacility.objects.filter(
                    serviceName=service_name,
                    employee=superAdmin_id,
            ).exists():
                return Response(
                    {'error': 'A service with this name already exists for the selected category and subcategory.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Retrieve the category and subcategory based on the validated data
            try:
                superAdmin = SuperAdmin.objects.get(id=superAdmin_id)
            except (SuperAdmin.DoesNotExist, SuperAdminSerializer.DoesNotExist):
                return Response(
                    {'error': 'Category or Subcategory not found.'},
                    status=status.HTTP_404_NOT_FOUND
                )

            # Save the grooming service
            training_service = serializer.save()

            # Serialize the entire category and subcategory data
            SuperAdmin_serializer = SuperAdminSerializer(superAdmin)

            # Include the serialized category and subcategory data in the response
            response_data = serializer.data
            response_data['superAdminData'] = SuperAdmin_serializer.data

            return Response(response_data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# class UpdateTrainingServiceAPIView(APIView):
#     def post(self, request):
#         id = request.query_params.get('id')
#
#         # Fetch the grooming service facility using the provided ID
#         try:
#             facility = TrainingServiceFacility.objects.get(pk=id)
#         except TrainingServiceFacility.DoesNotExist:
#             return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
#
#         # Initialize the serializer with the existing facility data and request data for updates
#         serializer = TrainingServiceFacilitySerializer(facility, data=request.data, partial=True)
#
#         if serializer.is_valid():
#             # Fetch the category from validated data, if provided
#             category = serializer.validated_data.get('groomingCategory', facility.groomingCategory)
#
#             # Fetch the category object to ensure it exists
#             try:
#                 SuperAdmin_instance = SuperAdmin.objects.get(id=category.id)
#             except SuperAdmin.DoesNotExist:
#                 return Response({'error': 'Category not found.'}, status=status.HTTP_404_NOT_FOUND)
#
#             # Serialize the category data
#             SuperAdmin_serializer = SuperAdminSerializer(SuperAdmin_instance)
#             # Update and save the facility with the validated data
#             serializer.save(superAdmin=SuperAdmin_instance)
#             # Include the serialized category and subcategory data in the response
#             response_data = serializer.data
#             response_data['superAdminData'] = SuperAdmin_serializer.data
#
#             return Response(response_data, status=status.HTTP_200_OK)
#
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class UpdateTrainingServiceAPIView(APIView):
    def post(self, request):
        # Log the incoming request data

        # Retrieve the facility ID from query parameters
        facility_id = request.query_params.get('id')

        # Fetch the training service facility using the provided ID
        try:
            facility = TrainingServiceFacility.objects.get(pk=facility_id)
        except TrainingServiceFacility.DoesNotExist:
            return Response({'detail': 'Training service facility not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Initialize the serializer with the existing facility data and request data for updates
        serializer = TrainingServiceFacilitySerializer(facility, data=request.data, partial=True)

        if serializer.is_valid():
            # Attempt to fetch the `superAdmin` from validated data, if provided
            superAdmin_instance = None
            if 'superAdmin' in serializer.validated_data:
                superAdmin_id = serializer.validated_data.get('superAdmin').id
                try:
                    superAdmin_instance = SuperAdmin.objects.get(id=superAdmin_id)
                except SuperAdmin.DoesNotExist:
                    return Response({'error': 'SuperAdmin not found.'}, status=status.HTTP_404_NOT_FOUND)

            # Save the updated facility data with the associated superAdmin if present
            updated_facility = serializer.save(superAdmin=superAdmin_instance)

            # Serialize the updated superAdmin data
            superAdmin_serializer = SuperAdminSerializer(
                updated_facility.employee) if updated_facility.employee else None

            # Include the serialized superAdmin data in the response if available
            response_data = serializer.data
            if superAdmin_serializer:
                response_data['superAdminData'] = superAdmin_serializer.data

            return Response(response_data, status=status.HTTP_200_OK)

        # Return validation errors if the serializer is not valid
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteTrainingServiceAPIView(APIView):
    def post(self, request):
        id = request.query_params.get('id')
        try:
            facility = TrainingServiceFacility.objects.get(pk=id)
        except TrainingServiceFacility.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        facility.delete()
        return Response({'detail': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class FetchAllTrainingServicesAPIView(APIView):
    def post(self, request):
        try:
            # Retrieve all training service facilities ordered by creation date
            facilities = TrainingServiceFacility.objects.select_related('employee').order_by('-createdAt')

            # Check if any facilities were found
            if not facilities.exists():
                return Response(
                    {'error': 'No training service facilities found.'},
                    status=status.HTTP_204_NO_CONTENT
                )

            response_data = []

            for facility in facilities:
                # Serialize each training service facility
                facility_data = TrainingServiceFacilitySerializer(facility).data

                # Debugging: Print facility and employee details
                print(f"Facility ID: {facility.id}, Employee ID: {facility.employee.id if facility.employee else 'No Employee'}")

                # Retrieve the employee (superAdmin) associated with the training service
                superAdmin = facility.employee

                if superAdmin:
                    # Debugging: Print SuperAdmin details before serialization
                    print(f"SuperAdmin Data: {superAdmin}")

                    # Serialize the SuperAdmin data
                    superAdmin_data = SuperAdminSerializer(superAdmin).data

                    # Debugging: Check serialized data
                    print(f"Serialized SuperAdmin Data: {superAdmin_data}")

                    facility_data['superAdminData'] = superAdmin_data
                else:
                    # Handle cases where the SuperAdmin data might not be found
                    facility_data['superAdminData'] = None

                # Append the combined data to the response
                response_data.append(facility_data)

            return Response(response_data, status=status.HTTP_200_OK)

        except Exception as e:
            # Log any unexpected errors and return a 500 response
            print(f"Error fetching training service facilities: {str(e)}")
            return Response(
                {'error': 'An error occurred while fetching training service facilities.'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class FetchTrainingServiceByIdAPIView(APIView):
    permission_classes = [AllowAny]  # Adjust permissions as needed

    def post(self, request):
        # Expect 'id' to be provided in the request query parameters for POST requests
        facility_id = request.query_params.get('id')

        if not facility_id:
            return Response({'error': 'ID not provided.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Fetch the grooming service by its primary key
            facility = TrainingServiceFacility.objects.get(pk=facility_id)
        except TrainingServiceFacility.DoesNotExist:
            return Response({'error': 'facility Not found.'}, status=status.HTTP_204_NO_CONTENT)

        # Serialize the grooming service
        facility_data = TrainingServiceFacilitySerializer(facility).data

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
    def post(self, request):
        # Extracting the 'id' and 'status' from the request data
        facility_id = request.data.get('id')
        facility_status = request.data.get('status')

        if not facility_id:
            return Response({'detail': 'ID not provided.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Fetch the grooming service by its primary key
            facility = TrainingServiceFacility.objects.get(pk=facility_id)
        except TrainingServiceFacility.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Updating the status of the facility
        if facility_status is not None:
            facility.status = facility_status
            facility.save(update_fields=['status'])

            # Serialize the updated facility to return the latest state
            serializer = TrainingServiceFacilitySerializer(facility)
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            return Response({'detail': 'Status not provided.'}, status=status.HTTP_400_BAD_REQUEST)


class UpdateTrainingServiceStaffAPIView(APIView):
    def post(self, request, format=None):
        # Get the primary key from query parameters
        pk = request.query_params.get('pk')
        if not pk:
            return Response({"detail": "pk is required in query parameters."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Retrieve the TrainingServiceList object by pk
            training_service = TrainingServiceFacility.objects.get(pk=pk)
        except TrainingServiceFacility.DoesNotExist:
            return Response({"detail": "Training service not found."}, status=status.HTTP_404_NOT_FOUND)

        # Initialize the serializer with the partial update data
        serializer = TrainingServiceFacilitySerializer(training_service, data=request.data, partial=True)

        # Validate and save the data if it's valid
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        # Return errors if the serializer is invalid
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateServiceDurationAPIView(views.APIView):
    # permission_classes = [AllowAny]

    def post(self, request, ):
        pk = request.query_params.get('pk')
        try:
            # Fetch the object based on the provided primary key (pk)
            training_service = TrainingServiceFacility.objects.get(pk=pk)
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
        serializer = TrainingServiceFacilitySerializer(training_service)
        return Response(serializer.data, status=status.HTTP_200_OK)