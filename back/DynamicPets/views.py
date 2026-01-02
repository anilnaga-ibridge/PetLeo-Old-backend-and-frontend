from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.paginator import Paginator
from django.db.models import Q
from .models import PetBreed, PetType
from .serializers import PetTypeSerializer
from SuperAdmin.permissions import IsAuthenticatedOrSuperAdmin, IsSuperAdmin, IsSuperAdminOrActiveMainUser, IsSuperAdminOrVerifiedMainUser


class CreateDynamicPetTypeAPI(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    def post(self, request):
        name = request.data.get('name')
        
        if not name:
            return Response({'error': 'Missing required fields.'}, status=status.HTTP_400_BAD_REQUEST)
        
          # Exclude the current instance from the uniqueness check
        if PetType.objects.filter(name=name).exists():
            return Response({'error': 'A PetType with this name and petTypeId already exists.'}, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = PetTypeSerializer(data=request.data)
        
        if serializer.is_valid():
            serializer.save()
            
            return Response({
                'results': serializer.data,
                'message': 'Pet-type created successfully.'
                }, status=status.HTTP_201_CREATED)
        return Response({'error': 'Error creating. Please try again later!'}, status=status.HTTP_400_BAD_REQUEST)
    

class FetchAllDynamicPetTypesAPI(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    def post(self, request):
        try:
            # Convert page and page_size to integers safely
            page = int(request.data.get('page', 1))
            page_size = int(request.data.get('page_size', 10))

            search_query = request.data.get('q', '').strip().lower()
            options = request.data.get('options', {})

            # Fetch and filter petTypeIds
            petTypeId_queryset = PetType.objects.all().order_by('name')
            filters = Q()

            if search_query:
                filters &= (
                    Q(name__icontains=search_query) |
                    Q(key__icontains=search_query)
                )

            petTypeId_queryset = petTypeId_queryset.filter(filters)

            # If page_size is -1, return all data without pagination
            if page_size == -1:
                serializer = PetTypeSerializer(petTypeId_queryset, many=True)
                formatted_data = {item['name']: item for item in serializer.data}

                return Response({
                    'results': serializer.data,
                    'total_count': petTypeId_queryset.count(),
                    'page': 1,
                    'pages': 1,
                    'formatted_results': formatted_data,
                }, status=status.HTTP_200_OK)

            # Pagination
            paginator = Paginator(petTypeId_queryset, page_size)
            petTypeId_page = paginator.get_page(page)  # Handles invalid pages

            serializer = PetTypeSerializer(petTypeId_page, many=True)
            formatted_data = {item['name']: item for item in serializer.data}

            return Response({
                'total_count': paginator.count,
                'pages': paginator.num_pages,
                'page': petTypeId_page.number,  # Ensure correct current page is returned
                'results': serializer.data,
                'formatted_results': formatted_data,
            }, status=status.HTTP_200_OK)

        except ValueError:
            return Response({'error': 'Invalid page or page_size value'}, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    

class UpdateDynamicPetTypeAPI(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    def post(self, request):
        petTypeId = request.query_params.get('id')
        name = request.data.get('name')
        
        try:
            # Fetch the actual instance instead of a boolean
            petType = PetType.objects.get(pk=petTypeId)
            
            # Check for uniqueness of (name, unit, input_type) excluding the current instance
            if PetType.objects.filter(name=name).exclude(pk=petTypeId).exists():
                return Response({'error': 'A petType with the same name, unit, and input type already exists.'}, status=status.HTTP_400_BAD_REQUEST)
        
        except PetType.DoesNotExist:
            return Response({'error': 'Complaints petType not found.'}, status=status.HTTP_404_NOT_FOUND)
        
        serializer = PetTypeSerializer(petType, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'results': serializer.data,
                'message': 'PetType updated successfully.',
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

class DeleteDynamicPetTypeAPI(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    def post(self, request):
        petTypeId = request.data.get('id')
        try:
            petType = PetType.objects.get(pk=petTypeId)
        except PetType.DoesNotExist:
            return Response({'error': 'Error finding the PetType with this id'}, status=status.HTTP_400_BAD_REQUEST)
            
        petType.delete()
        return Response({'message': 'PetType deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)
    

# class FetchAllDynamicPetTypesAPI(APIView):
#     def post(self, request):
#         try:
#             page = int(request.data.get('page', 1))
#             page_size = int(request.data.get('page_size', 10))
#             search_query = request.data.get('q', '').strip().lower()
#             options = request.data.get('options', {})

#             petType_queryset = PetType.objects.all().order_by('name')
#             filters = Q()

#             if search_query:
#                 filters &= (
#                     Q(name__icontains=search_query) |
#                     Q(unit__icontains=search_query) |
#                     Q(input_type__icontains=search_query) |
#                     Q(description__icontains=search_query)
#                 )

#             petType_queryset = petType_queryset.filter(filters)

#             if page_size == -1:
#                 serializer = PetTypeSerializer(petType_queryset, many=True)
#                 data = serializer.data

#                 # 🔥 Add breeds to each petType
#                 for item in data:
#                     try:
#                         pet_breed = PetBreed.objects.get(petType__id=item['id'])
#                         item['breeds'] = pet_breed.breed
#                     except PetBreed.DoesNotExist:
#                         item['breeds'] = []

#                 formatted_data = {item['name']: item for item in data}

#                 return Response({
#                     'results': data,
#                     'total_count': petType_queryset.count(),
#                     'page': 1,
#                     'pages': 1,
#                     'formatted_results': formatted_data,
#                 }, status=status.HTTP_200_OK)

#             # Pagination
#             paginator = Paginator(petType_queryset, page_size)
#             petType_page = paginator.get_page(page)

#             serializer = PetTypeSerializer(petType_page, many=True)
#             data = serializer.data

#             # 🔥 Add breeds to each petType
#             for item in data:
#                 try:
#                     pet_breed = PetBreed.objects.get(petType__id=item['id'])
#                     item['breeds'] = pet_breed.breed
#                 except PetBreed.DoesNotExist:
#                     item['breeds'] = []

#             formatted_data = {item['name']: item for item in data}

#             return Response({
#                 'total_count': paginator.count,
#                 'pages': paginator.num_pages,
#                 'page': petType_page.number,
#                 'results': data,
#                 'formatted_results': formatted_data,
#             }, status=status.HTTP_200_OK)

#         except ValueError:
#             return Response({'error': 'Invalid page or page_size value'}, status=status.HTTP_400_BAD_REQUEST)

#         except Exception as e:
#             return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# class SwitchDynamicPetTypeStatusAPIView(APIView):
#     def post(self, request):
#         id = request.data.get('id')
#         petTypeIdStatus = request.data.get('status')

#         try:
#             petTypeId = PetType.objects.get(pk=id)
#         except PetType.DoesNotExist:
#             return Response({'error': 'petTypeId Not found.'}, status=status.HTTP_404_NOT_FOUND)

#         serializer = PetTypeSerializer(petTypeId, data=request.data, partial=True)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_200_OK)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
