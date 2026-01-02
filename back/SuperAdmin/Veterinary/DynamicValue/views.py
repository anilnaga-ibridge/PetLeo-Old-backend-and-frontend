# from rest_framework import status
# from rest_framework.response import Response
# from rest_framework.views import APIView
# from django.db import transaction
# from .serializers import DynamicValueSerializer
# from ServiceProvider.models import MainUser
# from SuperAdmin.models import SuperAdmin, DynamicValue
# from Customers.models import Pet


# class CreateDynamicValuesAPI(APIView):
#     """
#     API to create multiple vital values for a pet in a single request.
#     """
#     @transaction.atomic
#     def post(self, request):
#         print('req.data', request.data)
#         mainUserId = request.query_params.get('userId')
#         petId = request.data.get('pet')
#         print('mainUserId', mainUserId)

#         if not mainUserId:
#             return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

#         # Check if the user exists in MainUser or SuperAdmin
#         user = None
#         try:
#             user = MainUser.objects.get(id=mainUserId)
#         except MainUser.DoesNotExist:
#             try:
#                 user = SuperAdmin.objects.get(id=mainUserId)
#             except SuperAdmin.DoesNotExist:
#                 return Response({'error': 'User ID not found in MainUser or SuperAdmin table.'}, status=status.HTTP_404_NOT_FOUND)
        
#         if not petId:
#             return Response({'error': 'Pet ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)
        
#         try:
#             pet = Pet.objects.get(id=petId)
#         except Pet.DoesNotExist:
#             return Response({'error': 'Pet Not Found.'}, status=status.HTTP_400_BAD_REQUEST)
        
#          # Ensure `values` key exists in request data
#         values = request.data.get('values')
#         if not values or not isinstance(values, list):
#             return Response({'error': 'Values must be a non-empty list.'}, status=status.HTTP_400_BAD_REQUEST)

#         serializer = DynamicValueSerializer(data=request.data, context={'user': user, 'pet': pet})
#         print('serializer', serializer)
#         print('serializer.is_valid()', serializer.is_valid())
#         print('serializer.err', serializer.errors)
#         if serializer.is_valid():
#             serializer.save()
#             return Response({'message': 'Pet vital values created successfully.'}, status=status.HTTP_201_CREATED)

#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# class FetchAllDynamicValuesAPI(APIView):
#     """
#     API to fetch all dynamic values.
#     """
#     def post(self, request):
#         dynamic_values = DynamicValue.objects.all()
#         serializer = DynamicValueSerializer(dynamic_values, many=True)
#         return Response(serializer.data, status=status.HTTP_200_OK)


# class FetchDynamicValuesByModuleAPI(APIView):
#     """
#     API to fetch dynamic values by module.
#     """
#     def post(self, request):
#         module_name = request.data.get('module')
#         dynamic_values = DynamicValue.objects.filter(property__module=module_name)
#         if not dynamic_values.exists():
#             return Response({'error': 'No records found for the specified module.'}, status=status.HTTP_404_NOT_FOUND)
        
#         serializer = DynamicValueSerializer(dynamic_values, many=True)
#         return Response(serializer.data, status=status.HTTP_200_OK)


# class UpdateDynamicValueAPI(APIView):
#     """
#     API to update a specific dynamic value.
#     """
#     @transaction.atomic
#     def post(self, request):
#         value_id = request.query_params.get('value')
#         try:
#             dynamic_value = DynamicValue.objects.get(id=value_id)
#         except DynamicValue.DoesNotExist:
#             return Response({'error': 'Dynamic value not found.'}, status=status.HTTP_404_NOT_FOUND)

#         serializer = DynamicValueSerializer(dynamic_value, data=request.data, partial=True)
#         if serializer.is_valid():
#             serializer.save()
#             return Response({'message': 'Dynamic value updated successfully.'}, status=status.HTTP_200_OK)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# class DeleteDynamicValueAPI(APIView):
#     """
#     API to delete a specific dynamic value.
#     """
#     @transaction.atomic
#     def post(self, request):
#         value_id = request.query_params.get('value')
        
#         try:
#             dynamic_value = DynamicValue.objects.get(id=value_id)
#         except DynamicValue.DoesNotExist:
#             return Response({'error': 'Dynamic value not found.'}, status=status.HTTP_404_NOT_FOUND)
        
#         dynamic_value.delete()
#         return Response({'message': 'Dynamic value deleted successfully.'}, status=status.HTTP_200_OK)


# # class CreateDynamicValuesAPI(APIView):
# #     """
# #     API to create multiple vital values for a pet in a single request.
# #     """
# #     @transaction.atomic
# #     def post(self, request):
        
# #         mainUserId = request.query_params.get('userId')

# #         if not mainUserId:
# #             return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

# #         try:
# #             user = MainUser.objects.get(id=mainUserId)
# #         except MainUser.DoesNotExist:
# #             return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
# #         serializer = DynamicValueSerializer(data=request.data, partial=True, context={'user': user})
# #         if serializer.is_valid():
# #             pet = serializer.validated_data['pet']
# #             values = serializer.validated_data['values']
            
# #             dynamic_values = []
# #             errors = []

# #             for value_data in values:
# #                 property = value_data['property']
# #                 value = value_data['value']

# #                 # Validate value based on property input type
# #                 if property.input_type == 'number':
# #                     try:
# #                         float(value)
# #                     except ValueError:
# #                         errors.append(f'Invalid number value for {property.name}')
# #                         continue

# #                 elif property.input_type == 'select':
# #                     options = property.options if property.options else []
# #                     if value not in options:
# #                         errors.append(f'Invalid selection for {property.name}. Must be one of {options}.')
# #                         continue

# #                 pet_vital_values.append(PetVitalValue(
# #                     pet=pet,
# #                     property=property,
# #                     value=value
# #                 ))

# #             if errors:
# #                 return Response({'errors': errors}, status=status.HTTP_400_BAD_REQUEST)

# #             # Bulk create the valid pet vital values
# #             PetVitalValue.objects.bulk_create(pet_vital_values)
# #             return Response({'message': 'Pet vital values created successfully.'}, status=status.HTTP_201_CREATED)
        
# #         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# # class FetchAllDynamicValuesAPI(APIView):
# #     def get(self, request, pet_id):
# #         pet_vital_values = PetVitalValue.objects.filter(pet_id=pet_id)
# #         serializer = PetVitalValueSerializer(pet_vital_values, many=True)
# #         return Response(serializer.data, status=status.HTTP_200_OK)


# # class FetchAllDynamicValuesByModuleAPI(APIView):
# #     def get(self, request, pet_id):
# #         pet_vital_values = PetVitalValue.objects.filter(pet_id=pet_id)
# #         serializer = PetVitalValueSerializer(pet_vital_values, many=True)
# #         return Response(serializer.data, status=status.HTTP_200_OK)


# # class UpdateDynamicValuesAPI(APIView):
# #     def post(self, request, pet_id):
# #         vital_values_data = request.data.get('vital_values', [])
# #         response_data = []

# #         for value_data in vital_values_data:
# #             value_id = value_data.get('id')
# #             try:
# #                 pet_vital_value = PetVitalValue.objects.get(id=value_id, pet_id=pet_id)
# #                 serializer = PetVitalValueSerializer(pet_vital_value, data=value_data, partial=True)
# #                 if serializer.is_valid():
# #                     serializer.save()
# #                     response_data.append(serializer.data)
# #                 else:
# #                     return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
# #             except PetVitalValue.DoesNotExist:
# #                 return Response({'error': f'Pet vital value with id {value_id} not found.'}, status=status.HTTP_404_NOT_FOUND)

# #         return Response({'message': 'Pet vital values updated successfully.', 'data': response_data}, status=status.HTTP_200_OK)


# # class DeleteDynamicValuesAPI(APIView):
# #     def delete(self, request, pet_id):
# #         value_ids = request.data.get('value_ids', [])
# #         if not value_ids:
# #             return Response({'error': 'No value IDs provided.'}, status=status.HTTP_400_BAD_REQUEST)

# #         pet_vital_values = PetVitalValue.objects.filter(id__in=value_ids, pet_id=pet_id)
# #         deleted_count, _ = pet_vital_values.delete()

# #         return Response({'message': f'{deleted_count} pet vital values deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)
