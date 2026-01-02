from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from ServiceProvider.models import MainUser
from Settings.models import TrainingHours
from .serializers import TrainingHoursSerializer


class UpdateTrainingHoursAPIView(APIView):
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
            business_hour = TrainingHours.objects.filter(user=user, day_of_week=day_of_week).first()

            if business_hour:
                # If the business hour exists, update it with the new data
                serializer = TrainingHoursSerializer(business_hour, data=item, partial=True, context={'user': user})
                if serializer.is_valid():
                    serializer.save()
                    response_data.append(serializer.data)
                else:
                    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            else:
                # If no business hour record exists, create a new one
                serializer = TrainingHoursSerializer(data=item, context={'user': user})
                if serializer.is_valid():
                    serializer.save()
                    response_data.append(serializer.data)
                else:
                    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        return Response({
            "message": "Business hours updated successfully.",
            "data": response_data
        }, status=status.HTTP_200_OK)


class FetchTrainingHoursConfigAPIView(APIView):
    def post(self, request):
        mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
        # Assuming you want to fetch all business hours and sort them by ID
        business_hours = TrainingHours.objects.filter(user=user).order_by('id')  # Sort by id in ascending order

        # Prepare the response data
        response_data = [business_hour.to_dict() for business_hour in business_hours]  # Convert to dict

        return Response(response_data, status=status.HTTP_200_OK)


class TrainingDeleteBreaksAPIView(APIView):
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
                # Find the corresponding TrainingHours instance for the provided day_of_week
                instance = TrainingHours.objects.get(day_of_week=day_of_week)
            except TrainingHours.DoesNotExist:
                # Handle case where no TrainingHours exists for the given day_of_week
                responses.append({
                    'day_of_week': day_of_week,
                    'status': 'Failed: TrainingHours not found for this day'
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


# class TrainingHoursBulkUpdateAPIView(APIView):
#     def post(self, request):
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
#         # Create a mapping of day_of_week to the corresponding data
#         response_data = []
#         for item in full_data:
#             day_of_week = item.get('day_of_week')
#             if not day_of_week:
#                 return Response(
#                     {'error': 'Each business hour entry must include a "day_of_week".'},
#                     status=status.HTTP_400_BAD_REQUEST
#                 )
#
#             # Add the user ID to the item
#             item['user'] = user.id
#
#             # Check if a record already exists for this user and day_of_week
#             business_hour = TrainingHours.objects.filter(user=user, day_of_week=day_of_week).first()
#
#             if business_hour:
#                 # If the business hour exists, update it with the new data
#                 serializer = TrainingHoursSerializer(business_hour, data=item, partial=True, context={'user': user})
#                 if serializer.is_valid():
#                     serializer.save()
#                     response_data.append(serializer.data)
#                 else:
#                     return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
#             else:
#                 # If no business hour record exists, create a new one
#                 serializer = TrainingHoursSerializer(data=item, context={'user': user})
#                 if serializer.is_valid():
#                     serializer.save()
#                     response_data.append(serializer.data)
#                 else:
#                     return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
#
#         return Response({
#             "message": "Business hours updated successfully.",
#             "data": response_data
#         }, status=status.HTTP_200_OK)


# class FetchTrainingHoursAPIView(APIView):
#     def post(self, request):
#         business_hours = TrainingHours.objects.all()
#         serializer = TrainingHoursSerializer(business_hours, many=True)
#         return Response(serializer.data)