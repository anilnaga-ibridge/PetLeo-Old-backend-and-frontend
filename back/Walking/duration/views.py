import copy

from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.exceptions import ObjectDoesNotExist

from ServiceProvider.models import MainUser
from Walking.models import WalkingDurationList
from Walking.duration.serializers import WalkingDurationListSerializer
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed

class AddWalkingDurationAPIView(APIView):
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

        serializer = WalkingDurationListSerializer(data=request.data, context={'user': user})

        # Check if serializer is valid
        if serializer.is_valid():
            hours = serializer.validated_data['hours']
            minutes = serializer.validated_data.get('minutes')
            price = serializer.validated_data.get('price')
            # superAdmin_id = serializer.validated_data['employee'].id

            # Check if a walking duration with the same hours, minutes, and price already exists for the same employee
            if WalkingDurationList.objects.filter(
                    hours=hours,
                    minutes=minutes,
                    price=price,
                    user=user,
                    # employee_id=superAdmin_id,
            ).exists():
                return Response(
                    {'error': 'A service with the same duration and price already exists.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Retrieve the SuperAdmin object to ensure it exists
            # try:
            #     superAdmin = SuperAdmin.objects.get(id=superAdmin_id)
            # except ObjectDoesNotExist:
            #     return Response(
            #         {'error': 'SuperAdmin not found.'},
            #         status=status.HTTP_404_NOT_FOUND
            #     )

            # Save the walking service using the validated data
            walking_service = serializer.save()

            # Serialize the SuperAdmin data for the response
            # superAdmin_serializer = SuperAdminSerializer(superAdmin)

            # Combine serialized walking service and SuperAdmin data
            response_data = serializer.data
            # response_data['superAdminData'] = superAdmin_serializer.data

            return Response(response_data, status=status.HTTP_201_CREATED)

        # Return validation errors if the serializer is not valid
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateWalkingDurationAPIView(APIView):
    def post(self, request):
        # Log the incoming request data
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            mainUserId = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)
        # Retrieve the facility ID from query parameters
        id = request.query_params.get('id')
        # mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        # Fetch the training service facility using the provided ID
        try:
            facility = WalkingDurationList.objects.get(pk=id, user=user)
        except WalkingDurationList.DoesNotExist:
            return Response({'error': 'Training service facility not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Initialize the serializer with the existing facility data and request data for updates
        serializer = WalkingDurationListSerializer(facility, data=request.data, partial=True, context={'user': user})

        if serializer.is_valid():
            # Attempt to fetch the `superAdmin` from validated data, if provided
            # superAdmin_instance = None
            # if 'superAdmin' in serializer.validated_data:
            #     superAdmin_id = serializer.validated_data.get('superAdmin').id
            #     try:
            #         superAdmin_instance = SuperAdmin.objects.get(id=superAdmin_id)
            #     except SuperAdmin.DoesNotExist:
            #         return Response({'error': 'SuperAdmin not found.'}, status=status.HTTP_404_NOT_FOUND)
            #
            # # Save the updated facility data with the associated superAdmin if present
            # updated_facility = serializer.save(superAdmin=superAdmin_instance)
            #
            # # Serialize the updated superAdmin data
            # superAdmin_serializer = SuperAdminSerializer(
            #     updated_facility.employee) if updated_facility.employee else None

            # Include the serialized superAdmin data in the response if available
            response_data = serializer.data
            # if superAdmin_serializer:
            #     response_data['superAdminData'] = superAdmin_serializer.data

            return Response(response_data, status=status.HTTP_200_OK)

        # Return validation errors if the serializer is not valid
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteWalkingDurationAPIView(APIView):
    def post(self, request):
        id = request.query_params.get('id')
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
            duration = WalkingDurationList.objects.get(pk=id, user=user)
        except WalkingDurationList.DoesNotExist:
            return Response({'error': 'ID Not found.'}, status=status.HTTP_404_NOT_FOUND)

        duration.delete()
        return Response({'message': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


# class FetchAllWalkingDurationsAPIView(APIView):
#     def post(self, request):
#         page_size = int(request.data.get('page_size', -1))
#         page = int(request.data.get('page', 1))
#         mainUserId = request.query_params.get('userId')
#
#         if not mainUserId:
#             return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)
#
#         try:
#             user = MainUser.objects.get(id=mainUserId)
#         except MainUser.DoesNotExist:
#             return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
#         try:
#             # Retrieve all walking durations ordered by creation date
#             durations = WalkingDurationList.objects.filter(user=user).order_by('-createdAt')
#
#             # Check if any durations were found
#             if not durations.exists():
#                 print("No walking durations found.")
#                 return Response(
#                     {'message': 'No walking durations found.'},
#                     status=status.HTTP_204_NO_CONTENT
#                 )
#
#             response_data = []
#
#             for duration in durations:
#                 # Serialize each walking duration
#                 duration_data = WalkingDurationListSerializer(duration, context={'user': user}).data
#
#                 # Retrieve the employee (superAdmin) associated with the walking duration
#                 # superAdmin = duration.employee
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
#                 #     duration_data['superAdminData'] = superAdmin_data
#                 # else:
#                 #     # Handle cases where the SuperAdmin data might not be found
#                 #     duration_data['superAdminData'] = None
#
#                 # Append the combined data to the response
#                 duration_data['all_data'] = copy.deepcopy(duration_data)
#                 response_data.append(duration_data)
#                 # duration_data['all_duration_data'] = response_data
#             return Response(response_data, status=status.HTTP_200_OK)
#
#         except Exception as e:
#             # Log any unexpected errors and return a 500 response
#             print(f"Error fetching walking durations: {str(e)}")
#             return Response(
#                 {'error': 'An error occurred while fetching walking durations.'},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )


class FetchAllWalkingDurationsAPIView(APIView):
    def post(self, request):
        page_size = int(request.data.get('page_size', -1))
        page = int(request.data.get('page', 1))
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

        filters = Q()
        if mainUserId:
            filters &= Q(user_id=mainUserId)

        durations = WalkingDurationList.objects.filter(user=user).order_by('-createdAt')
        duration_data = WalkingDurationListSerializer(durations, many=True, context={'user': user})
        response_data = duration_data.data

        if page_size == -1:
            return Response({
                'durations': response_data,
                'total_count': durations.count(),
                'page': 1,
                'page_size': 1,
            })

        paginator = Paginator(durations, page_size)
        total_count = paginator.count
        try:
            paginated_durations = paginator.page(page)
        except PageNotAnInteger:
            paginated_durations = paginator.page(1)
        except EmptyPage:
            paginated_durations = paginator.page(paginator.num_pages)

        paginated_durations_serializer = WalkingDurationListSerializer(paginated_durations, many=True, context={'user': user})
        paginated_durations_data = paginated_durations_serializer.data

        return Response({
            'durations': paginated_durations_data,
            'total_count': total_count,
            'page': page,
            'page_size': paginator.num_pages
        }, status=status.HTTP_200_OK)


class SwitchWalkingDurationStatusAPIView(APIView):
    def post(self, request):
        # Extracting the 'id' and 'status' from the request data
        duration_id = request.data.get('id')
        duration_status = request.data.get('status')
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

        if not duration_id:
            return Response({'error': 'ID not provided.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Fetch the grooming service by its primary key
            facility = WalkingDurationList.objects.get(pk=duration_id, user=user)
        except WalkingDurationList.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Updating the status of the facility
        if duration_status is not None:
            facility.status = duration_status
            facility.save(update_fields=['status'])

            # Serialize the updated facility to return the latest state
            serializer = WalkingDurationListSerializer(facility, context={'user': user})
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Status not provided.'}, status=status.HTTP_400_BAD_REQUEST)