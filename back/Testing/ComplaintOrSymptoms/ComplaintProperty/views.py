from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q

from SuperAdmin.Veterinary.ComplaintOrSymptoms.ComplaintProperty.serializers import DynamicPropertySerializer
from SuperAdmin.models import DynamicProperty


class CreateDynamicPropertyAPI(APIView):
    def post(self, request):
        name = request.data.get('name')
        # unit = request.data.get('unit', '')
        # description = request.data.get('description')
        module = request.data.get('module')
        # input_type = request.data.get('input_type')
        
        if not name or not module:
            return Response({'error': 'Missing required fields.'}, status=status.HTTP_400_BAD_REQUEST)
        
          # Exclude the current instance from the uniqueness check
        if DynamicProperty.objects.filter(name=name, module=module).exists():
            return Response({'error': 'A DynamicProperty with this name and module already exists.'}, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = DynamicPropertySerializer(data=request.data)
        
        if serializer.is_valid():
            serializer.save()
            
            return Response({
                'results': serializer.data,
                'message': 'Complaints Property created successfully.'
                }, status=status.HTTP_201_CREATED)
        return Response({'error': 'Error creating the complaints property. Please try again later!'}, status=status.HTTP_400_BAD_REQUEST)


class UpdateDynamicPropertyAPI(APIView):
    def post(self, request):
        name = request.data.get('name')
        unit = request.data.get('unit')
        input_type = request.data.get('input_type')
        # description = request.data.get('description')
        # module = request.data.get('module')
        propertyId = request.query_params.get('propertyId')
        
        if not propertyId:
            return Response({'error': 'Complaints property Id not found.'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # Fetch the actual instance instead of a boolean
            complaints_property = DynamicProperty.objects.get(pk=propertyId)
            
            # Check for uniqueness of (name, unit, input_type) excluding the current instance
            if DynamicProperty.objects.filter(name=name, unit=unit, input_type=input_type).exclude(pk=propertyId).exists():
                return Response({'error': 'A complaints property with the same name, unit, and input type already exists.'}, status=status.HTTP_400_BAD_REQUEST)
        
        except DynamicProperty.DoesNotExist:
            return Response({'error': 'Complaints property not found.'}, status=status.HTTP_404_NOT_FOUND)
        
        serializer = DynamicPropertySerializer(complaints_property, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'results': serializer.data,
                'message': 'Complaints Property updated successfully.',
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteDynamicPropertyAPI(APIView):
    def post(self, request):
        propertyId = request.query_params.get('propertyId')
        try:
            complaints_property = DynamicProperty.objects.get(pk=propertyId)
        except DynamicProperty.DoesNotExist:
            return Response({'error': 'Error finding the Property with this id'}, status=status.HTTP_400_BAD_REQUEST)
            
        complaints_property.delete()
        return Response({'message': 'Complaints Property deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class FetchAllDynamicPropertiesAPI(APIView):
    def post(self, request):
        complaints_properties = DynamicProperty.objects.all().order_by('-created_at')
        
        # Pagination
        page = request.query_params.get('page', 1)
        page_size = request.query_params.get('page_size', 10)
        
        paginator = Paginator(complaints_properties, page_size)
        try:
            complaints_properties = paginator.page(page)
        except PageNotAnInteger:
            complaints_properties = paginator.page(1)
        except EmptyPage:
            complaints_properties = paginator.page(paginator.num_pages)
        
        serializer = DynamicPropertySerializer(complaints_properties, many=True)
        
        return Response({
            'count': paginator.count,
            'total_pages': paginator.num_pages,
            'pages': page,
            'results': serializer.data
        }, status=status.HTTP_200_OK)
        

class FetchDynamicPropertiesByModule(APIView):
    def post(self, request):
        module = request.data.get('module')
        if not module:
            return Response({'error': 'To get the Data, Please provide the module name'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            modulebasedData = DynamicProperty.objects.filter(module=module).order_by('-created_at')
        except DynamicProperty.DoesNotExist:
            return Response({'error': 'Error fetching module based Data.'}, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = DynamicPropertySerializer(modulebasedData, many=True)

        return Response({'results': serializer.data}, status=status.HTTP_200_OK)