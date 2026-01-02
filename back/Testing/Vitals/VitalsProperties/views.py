from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q

from SuperAdmin.Veterinary.Vitals.VitalsProperties.serializers import VitalsPropertySerializer
from SuperAdmin.models import VitalsProperty


class CreateVitalPropertyAPI(APIView):
    def post(self, request):
        name = request.data.get('name')
        unit = request.data.get('unit')
        
        if not name or not unit:
            return Response({'error': 'Missing required fields.'}, status=status.HTTP_400_BAD_REQUEST)
        
          # Exclude the current instance from the uniqueness check
        if VitalsProperty.objects.filter(name=name, unit=unit).exists():
            return Response({'error': 'A VitalsProperty with this name and unit already exists.'}, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = VitalsPropertySerializer(data=request.data)
        
        if serializer.is_valid():
            serializer.save()
            
            return Response({
                'results': serializer.data,
                'message': 'Vital Property created successfully.'
                }, status=status.HTTP_201_CREATED)
        return Response({'error': 'Error creating the vital property. Please try again later!'}, status=status.HTTP_400_BAD_REQUEST)


class UpdateVitalPropertyAPI(APIView):
    def post(self, request):
        name = request.data.get('name')
        unit = request.data.get('unit')
        input_type = request.data.get('input_type')
        vitalPropertyId = request.query_params.get('vitalPropertyId')
        
        if not vitalPropertyId:
            return Response({'error': 'Vital property Id not found.'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # Fetch the actual instance instead of a boolean
            vital_property = VitalsProperty.objects.get(pk=vitalPropertyId)
            
            # Check for uniqueness of (name, unit, input_type) excluding the current instance
            if VitalsProperty.objects.filter(name=name, unit=unit, input_type=input_type).exclude(pk=vitalPropertyId).exists():
                return Response({'error': 'A vital property with the same name, unit, and input type already exists.'}, status=status.HTTP_400_BAD_REQUEST)
        
        except VitalsProperty.DoesNotExist:
            return Response({'error': 'Vital property not found.'}, status=status.HTTP_404_NOT_FOUND)
        
        serializer = VitalsPropertySerializer(vital_property, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'results': serializer.data,
                'message': 'Vital Property updated successfully.',
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteVitalPropertyAPI(APIView):
    def post(self, request):
        vitalPropertyId = request.query_params.get('vitalPropertyId')
        try:
            vital_property = VitalsProperty.objects.get(pk=vitalPropertyId)
        except VitalsProperty.DoesNotExist:
            return Response({'error': 'Error finding the Property with this id'}, status=status.HTTP_400_BAD_REQUEST)
            
        vital_property.delete()
        return Response({'message': 'Vital Property deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class FetchAllVitalPropertiesAPI(APIView):
    def post(self, request):
        vital_properties = VitalsProperty.objects.all().order_by('-created_at')
        
        # Pagination
        page = request.query_params.get('page', 1)
        page_size = request.query_params.get('page_size', 10)
        
        paginator = Paginator(vital_properties, page_size)
        try:
            vital_properties = paginator.page(page)
        except PageNotAnInteger:
            vital_properties = paginator.page(1)
        except EmptyPage:
            vital_properties = paginator.page(paginator.num_pages)
        
        serializer = VitalsPropertySerializer(vital_properties, many=True)
        
        return Response({
            'count': paginator.count,
            'total_pages': paginator.num_pages,
            'pages': page,
            'results': serializer.data
        }, status=status.HTTP_200_OK)