from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.paginator import Paginator
from django.db.models import Q
from .models import PetType
from .serializers import PetTypeSerializer


class CreateDynamicPetTypeAPI(APIView):
    def post(self, request):
        name = request.data.get('name')
        
        if not name:
            return Response({'error': 'Missing required fields.'}, status=status.HTTP_400_BAD_REQUEST)
        
          # Exclude the current instance from the uniqueness check
        if PetType.objects.filter(name=name).exists():
            return Response({'error': 'A ModuleChoice with this name and module already exists.'}, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = PetTypeSerializer(data=request.data)
        
        if serializer.is_valid():
            serializer.save()
            
            return Response({
                'results': serializer.data,
                'message': 'Pet-type created successfully.'
                }, status=status.HTTP_201_CREATED)
        return Response({'error': 'Error creating. Please try again later!'}, status=status.HTTP_400_BAD_REQUEST)
    

class FetchAllDynamicPetTypesAPI(APIView):
    def post(self, request):
        try:
            # Convert page and page_size to integers safely
            page = int(request.data.get('page', 1))
            page_size = int(request.data.get('page_size', 10))

            search_query = request.data.get('q', '').strip().lower()
            options = request.data.get('options', {})

            # Fetch and filter modules
            module_queryset = PetType.objects.all().order_by('name')
            filters = Q()

            if search_query:
                filters &= (
                    Q(name__icontains=search_query) |
                    Q(unit__icontains=search_query) |
                    Q(input_type__icontains=search_query) |
                    Q(description__icontains=search_query)
                )

            module_queryset = module_queryset.filter(filters)

            # If page_size is -1, return all data without pagination
            if page_size == -1:
                serializer = PetTypeSerializer(module_queryset, many=True)
                formatted_data = {item['name']: item for item in serializer.data}

                return Response({
                    'results': serializer.data,
                    'total_count': module_queryset.count(),
                    'page': 1,
                    'pages': 1,
                    'formatted_results': formatted_data,
                }, status=status.HTTP_200_OK)

            # Pagination
            paginator = Paginator(module_queryset, page_size)
            module_page = paginator.get_page(page)  # Handles invalid pages

            serializer = PetTypeSerializer(module_page, many=True)
            formatted_data = {item['name']: item for item in serializer.data}

            return Response({
                'total_count': paginator.count,
                'pages': paginator.num_pages,
                'page': module_page.number,  # Ensure correct current page is returned
                'results': serializer.data,
                'formatted_results': formatted_data,
            }, status=status.HTTP_200_OK)

        except ValueError:
            return Response({'error': 'Invalid page or page_size value'}, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    