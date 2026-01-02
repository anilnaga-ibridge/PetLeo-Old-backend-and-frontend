from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.exceptions import ObjectDoesNotExist
from MainApp.models import SuperAdmin, WalkingDurationList
from .serializers import SuperAdminSerializer, WalkingDurationListSerializer


class AddWalkingDurationAPIView(APIView):
    def post(self, request):
        serializer = WalkingDurationListSerializer(data=request.data)

        # Check if serializer is valid
        if serializer.is_valid():
            hours = serializer.validated_data['hours']
            minutes = serializer.validated_data.get('minutes')
            price = serializer.validated_data.get('price')
            superAdmin_id = serializer.validated_data['employee'].id

            # Check if a walking duration with the same hours, minutes, and price already exists for the same employee
            if WalkingDurationList.objects.filter(
                    hours=hours,
                    minutes=minutes,
                    price=price,
                    employee_id=superAdmin_id,
            ).exists():
                return Response(
                    {'error': 'A service with the same duration and price already exists.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Retrieve the SuperAdmin object to ensure it exists
            try:
                superAdmin = SuperAdmin.objects.get(id=superAdmin_id)
            except ObjectDoesNotExist:
                return Response(
                    {'error': 'SuperAdmin not found.'},
                    status=status.HTTP_404_NOT_FOUND
                )

            # Save the walking service using the validated data
            walking_service = serializer.save()

            # Serialize the SuperAdmin data for the response
            superAdmin_serializer = SuperAdminSerializer(superAdmin)

            # Combine serialized walking service and SuperAdmin data
            response_data = serializer.data
            response_data['superAdminData'] = superAdmin_serializer.data

            return Response(response_data, status=status.HTTP_201_CREATED)

        # Return validation errors if the serializer is not valid
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateWalkingDurationAPIView(APIView):
    def post(self, request):
        # Log the incoming request data

        # Retrieve the facility ID from query parameters
        facility_id = request.query_params.get('id')

        # Fetch the training service facility using the provided ID
        try:
            facility = WalkingDurationList.objects.get(pk=facility_id)
        except WalkingDurationList.DoesNotExist:
            return Response({'detail': 'Training service facility not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Initialize the serializer with the existing facility data and request data for updates
        serializer = WalkingDurationListSerializer(facility, data=request.data, partial=True)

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


class DeleteWalkingDurationAPIView(APIView):
    def post(self, request):
        id = request.query_params.get('id')
        try:
            facility = WalkingDurationList.objects.get(pk=id)
        except WalkingDurationList.DoesNotExist:
            return Response({'error': 'ID Not found.'}, status=status.HTTP_404_NOT_FOUND)

        facility.delete()
        return Response({'message': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class FetchAllWalkingDurationsAPIView(APIView):
    def post(self, request):
        try:
            # Retrieve all walking durations ordered by creation date
            durations = WalkingDurationList.objects.select_related('employee').order_by('-createdAt')

            # Check if any durations were found
            if not durations.exists():
                return Response(
                    {'message': 'No walking durations found.'},
                    status=status.HTTP_204_NO_CONTENT
                )

            response_data = []

            for duration in durations:
                # Serialize each walking duration
                duration_data = WalkingDurationListSerializer(duration).data

                # Debugging: Print duration and employee details
                print(f"Duration ID: {duration.id}, Employee ID: {duration.employee.id if duration.employee else 'No Employee'}")

                # Retrieve the employee (superAdmin) associated with the walking duration
                superAdmin = duration.employee

                if superAdmin:
                    # Debugging: Print SuperAdmin details before serialization
                    print(f"SuperAdmin Data: {superAdmin}")

                    # Serialize the SuperAdmin data
                    superAdmin_data = SuperAdminSerializer(superAdmin).data

                    # Debugging: Check serialized data
                    print(f"Serialized SuperAdmin Data: {superAdmin_data}")

                    duration_data['superAdminData'] = superAdmin_data
                else:
                    # Handle cases where the SuperAdmin data might not be found
                    duration_data['superAdminData'] = None

                # Append the combined data to the response
                response_data.append(duration_data)

            return Response(response_data, status=status.HTTP_200_OK)

        except Exception as e:
            # Log any unexpected errors and return a 500 response
            print(f"Error fetching walking durations: {str(e)}")
            return Response(
                {'error': 'An error occurred while fetching walking durations.'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class SwitchWalkingDurationStatusAPIView(APIView):
    def post(self, request):
        # Extracting the 'id' and 'status' from the request data
        duration_id = request.data.get('id')
        duration_status = request.data.get('status')

        if not duration_id:
            return Response({'detail': 'ID not provided.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Fetch the grooming service by its primary key
            facility = WalkingDurationList.objects.get(pk=duration_id)
        except WalkingDurationList.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Updating the status of the facility
        if duration_status is not None:
            facility.status = duration_status
            facility.save(update_fields=['status'])

            # Serialize the updated facility to return the latest state
            serializer = WalkingDurationListSerializer(facility)
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            return Response({'detail': 'Status not provided.'}, status=status.HTTP_400_BAD_REQUEST)