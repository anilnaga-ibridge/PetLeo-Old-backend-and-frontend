from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db import transaction
from SuperAdmin.models import VitalsProperty, PetVitalValue
from .serializers import BulkPetVitalValueSerializer, PetVitalValueSerializer
from Customers.models import Pet


class BulkCreatePetVitalValuesAPI(APIView):
    """
    API to create multiple vital values for a pet in a single request.
    """
    @transaction.atomic
    def post(self, request):
        serializer = BulkPetVitalValueSerializer(data=request.data)
        if serializer.is_valid():
            pet = serializer.validated_data['pet']
            values = serializer.validated_data['values']
            
            pet_vital_values = []
            errors = []

            for value_data in values:
                property = value_data['property']
                value = value_data['value']

                # Validate value based on property input type
                if property.input_type == 'number':
                    try:
                        float(value)
                    except ValueError:
                        errors.append(f'Invalid number value for {property.name}')
                        continue

                elif property.input_type == 'select':
                    options = property.options if property.options else []
                    if value not in options:
                        errors.append(f'Invalid selection for {property.name}. Must be one of {options}.')
                        continue

                pet_vital_values.append(PetVitalValue(
                    pet=pet,
                    property=property,
                    value=value
                ))

            if errors:
                return Response({'errors': errors}, status=status.HTTP_400_BAD_REQUEST)

            # Bulk create the valid pet vital values
            PetVitalValue.objects.bulk_create(pet_vital_values)
            return Response({'message': 'Pet vital values created successfully.'}, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class FetchAllPetVitalValuesAPI(APIView):
    def get(self, request, pet_id):
        pet_vital_values = PetVitalValue.objects.filter(pet_id=pet_id)
        serializer = PetVitalValueSerializer(pet_vital_values, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class BulkUpdatePetVitalValuesAPI(APIView):
    def post(self, request, pet_id):
        vital_values_data = request.data.get('vital_values', [])
        response_data = []

        for value_data in vital_values_data:
            value_id = value_data.get('id')
            try:
                pet_vital_value = PetVitalValue.objects.get(id=value_id, pet_id=pet_id)
                serializer = PetVitalValueSerializer(pet_vital_value, data=value_data, partial=True)
                if serializer.is_valid():
                    serializer.save()
                    response_data.append(serializer.data)
                else:
                    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            except PetVitalValue.DoesNotExist:
                return Response({'error': f'Pet vital value with id {value_id} not found.'}, status=status.HTTP_404_NOT_FOUND)

        return Response({'message': 'Pet vital values updated successfully.', 'data': response_data}, status=status.HTTP_200_OK)


class BulkDeletePetVitalValuesAPI(APIView):
    def delete(self, request, pet_id):
        value_ids = request.data.get('value_ids', [])
        if not value_ids:
            return Response({'error': 'No value IDs provided.'}, status=status.HTTP_400_BAD_REQUEST)

        pet_vital_values = PetVitalValue.objects.filter(id__in=value_ids, pet_id=pet_id)
        deleted_count, _ = pet_vital_values.delete()

        return Response({'message': f'{deleted_count} pet vital values deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)
