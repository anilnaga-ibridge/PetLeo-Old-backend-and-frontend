from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from ServiceProvider.models import MainUser
from Settings.models import BusinessHours
from .serializers import BusinessHoursSerializer


class UpdateBusinessHoursAPIView(APIView):
    def post(self, request):

        # Fetch the user ID from query parameters
        main_user_id = request.query_params.get('userId')
        if not main_user_id:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=main_user_id)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        # Fetch the 'fullData' from the request data
        full_data = request.data.get('fullData', [])
        if not isinstance(full_data, list):
            return Response({'error': 'Invalid data format. Expected a list of business hours.'},
                            status=status.HTTP_400_BAD_REQUEST)

        response_data = []
        for item in full_data:
            day_of_week = item.get('day_of_week')
            if not day_of_week:
                return Response(
                    {'error': 'Each business hour entry must include a "day_of_week".'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Add the user ID to the item
            item['user'] = user.id

            # Check if a record already exists for this user and day_of_week
            business_hour = BusinessHours.objects.filter(user=user, day_of_week=day_of_week).first()

            if business_hour:
                # If the business hour exists, update it with the new data
                serializer = BusinessHoursSerializer(business_hour, data=item, partial=True, context={'user': user})
                if serializer.is_valid():
                    serializer.save()
                    response_data.append(serializer.data)
                else:
                    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            else:
                # If no business hour record exists, create a new one
                serializer = BusinessHoursSerializer(data=item, context={'user': user})
                if serializer.is_valid():
                    serializer.save()
                    response_data.append(serializer.data)
                else:
                    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        return Response({
            "message": "Business hours updated successfully.",
            "data": response_data
        }, status=status.HTTP_200_OK)


class FetchBusinessHoursConfigAPIView(APIView):
    def post(self, request):
        mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
        # Assuming you want to fetch all business hours and sort them by ID
        business_hours = BusinessHours.objects.filter(user=user).order_by('id')  # Sort by id in ascending order

        # Prepare the response data
        response_data = [business_hour.to_dict() for business_hour in business_hours]  # Convert to dict

        return Response(response_data, status=status.HTTP_200_OK)


class DeleteBreaksAPIView(APIView):
    def post(self, request):
        business_hours_data = request.data.get('fullData', [])
        responses = []

        # Validate that the request contains the required data
        if not business_hours_data:
            return Response({"error": "No data provided"}, status=status.HTTP_400_BAD_REQUEST)

        for data in business_hours_data:
            day_of_week = data.get('day_of_week')
            breaks_to_delete = data.get('breaks_to_delete', [])  # List of breaks to delete

            # Ensure both `day_of_week` and `breaks_to_delete` are provided
            if not day_of_week or not breaks_to_delete:
                responses.append({
                    'day_of_week': day_of_week or "N/A",
                    'status': 'Failed: Missing day_of_week or breaks_to_delete'
                })
                continue

            try:
                # Find the corresponding BusinessHours instance for the provided day_of_week
                instance = BusinessHours.objects.get(day_of_week=day_of_week)
            except BusinessHours.DoesNotExist:
                # Handle case where no BusinessHours exists for the given day_of_week
                responses.append({
                    'day_of_week': day_of_week,
                    'status': 'Failed: BusinessHours not found for this day'
                })
                continue

            # Assuming breaks is a list of dictionaries (or JSONField) like:
            # breaks = [{'start_time': '09:00', 'end_time': '09:30'}, ...]
            current_breaks = instance.breaks  # Assuming `breaks` is a list field (JSONField)

            # Find and remove the matching breaks
            updated_breaks = [
                break_item for break_item in current_breaks
                if not any(
                    break_item['start'] == break_to_delete['start'] and
                    break_item['end'] == break_to_delete['end']
                    for break_to_delete in breaks_to_delete
                )
            ]

            # Check if any breaks were actually removed
            if len(updated_breaks) == len(current_breaks):
                responses.append({
                    'day_of_week': day_of_week,
                    'status': 'No matching breaks found for deletion'
                })
                continue

            # Update the instance's breaks and save it
            instance.breaks = updated_breaks
            instance.save()

            responses.append({
                'day_of_week': day_of_week,
                'status': 'Breaks updated successfully',
                'updated_breaks': updated_breaks,
            })

        return Response(responses, status=200)


# class AddNewBusinessHoursAPIView(APIView):
#     def post(self, request):
#         print('request.data', request.data)
#         # Fetch the user ID from query parameters
#         main_user_id = request.query_params.get('userId')
#         if not main_user_id:
#             return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)
#
#         try:
#             user = MainUser.objects.get(id=main_user_id)
#         except MainUser.DoesNotExist:
#             return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
#
#         # Fetch the 'fullData' from the request data
#         full_data = request.data.get('fullData', [])
#         if not isinstance(full_data, list):
#             return Response({'error': 'Invalid data format. Expected a list of business hours.'},
#                             status=status.HTTP_400_BAD_REQUEST)
#
#         # Add the user ID to each item in the fullData list
#         for item in full_data:
#             item['user'] = user.id
#
#         # Validate uniqueness of day_of_week for the user
#         day_of_week = item.get('day_of_week')
#         if not day_of_week:
#             return Response(
#                 {'error': 'Each business hour entry must include a "day_of_week".'},
#                 status=status.HTTP_400_BAD_REQUEST
#             )
#
#         # Check if a record already exists for this user and day_of_week
#         if BusinessHours.objects.filter(user=user, day_of_week=day_of_week).exists():
#             return Response(
#                 {'error': f"Business hours for {day_of_week} already exist for this user."},
#                 status=status.HTTP_400_BAD_REQUEST
#                 )
#
#         # Serialize the data and pass the user in context
#         serializer = BusinessHoursSerializer(data=full_data, many=True, context={'user': user})
#         if serializer.is_valid():
#             serializer.save()  # Save all business hours
#             return Response({"message": "Business hours added successfully.", "data": serializer.data},
#                             status=status.HTTP_201_CREATED)
#
#         # If validation fails, return the errors
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# class BusinessHoursBulkUpdateAPIView(APIView):
#     def post(self, request):
#         mainUserId = request.query_params.get('userId')
#
#         if not mainUserId:
#             return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)
#
#         try:
#             user = MainUser.objects.get(id=mainUserId)
#         except MainUser.DoesNotExist:
#             return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
#         business_hours_data = request.data['fullData']
#         responses = []
#
#         # Create a mapping of day_of_week to the corresponding data
#         day_of_week_map = {}
#         for data in business_hours_data:
#             day_of_week = data.get('day_of_week')
#             if day_of_week:
#                 day_of_week_map[day_of_week] = data
#
#         # Update BusinessHours for each day_of_week
#         for day, data in day_of_week_map.items():
#             # Ensure only one instance is retrieved
#             try:
#                 instance = BusinessHours.objects.get(day_of_week=day)
#             except BusinessHours.MultipleObjectsReturned:
#                 # Handle duplicates by choosing the first one or another logic
#                 instance = BusinessHours.objects.filter(day_of_week=day).first()
#
#             # Update fields
#             instance.opens_at = data.get('opens_at', instance.opens_at)
#             instance.closes_at = data.get('closes_at', instance.closes_at)
#             instance.is_day_off = data.get('is_day_off', instance.is_day_off)
#             instance.breaks = data.get('breaks', [])
#             instance.save()
#
#             # Serialize the updated instance to prepare for response
#             serializer = BusinessHoursSerializer(instance, context={'user': user})
#             responses.append(serializer.data)
#
#         return Response(responses, status=status.HTTP_200_OK)


# class FetchBusinessHoursAPIView(APIView):
#     def post(self, request):
#         business_hours = BusinessHours.objects.all()
#         serializer = BusinessHoursSerializer(business_hours, many=True)
#         return Response(serializer.data)