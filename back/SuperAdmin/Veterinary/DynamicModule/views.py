from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.paginator import Paginator
from django.db.models import Q
from django.db import connection
from rest_framework.permissions import AllowAny, IsAuthenticated

from SuperAdmin.models import ModuleChoice, SuperAdmin
from ServiceProvider.models import MainUser
from SuperAdmin.Veterinary.DynamicModule.serilalizers import DynamicModuleSerializer
from SuperAdmin.permissions import IsAuthenticatedOrSuperAdmin, IsSuperAdmin, IsSuperAdminOrActiveMainUser, IsSuperAdminOrVerifiedMainUser



class CreateDynamicModuleAPI(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def post(self, request):
        name = request.data.get('name')
        userId = request.data.get('created_by')

        if not name or not userId:
            return Response({'error': 'Missing required fields.'}, status=status.HTTP_400_BAD_REQUEST)

        user = None
        is_admin = False
        is_superadmin = False

        try:
            user = MainUser.objects.get(id=userId)
            is_admin = True
        except MainUser.DoesNotExist:
            try:
                user = SuperAdmin.objects.get(id=userId)
                is_superadmin = True
            except SuperAdmin.DoesNotExist:
                return Response({'error': 'Invalid user ID.'}, status=status.HTTP_400_BAD_REQUEST)

        if ModuleChoice.objects.filter(name=name, created_by=userId).exists():
            return Response({'error': 'A ModuleChoice with this name already exists for this user.'}, status=status.HTTP_400_BAD_REQUEST)

        # Prepare data with flags
        mutable_data = request.data.copy()
        mutable_data['is_admin'] = is_admin
        mutable_data['is_superadmin'] = is_superadmin

        serializer = DynamicModuleSerializer(data=mutable_data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'results': serializer.data,
                'message': 'Module created successfully.'
            }, status=status.HTTP_201_CREATED)

        return Response({'error': 'Validation failed.', 'details': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


class UpdateDynamicModuleAPI(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    def post(self, request):
        moduleId = request.query_params.get('module')
        name = request.data.get('name')
        description = request.data.get('description')
        
        try:
            # Fetch the actual instance instead of a boolean
            module = ModuleChoice.objects.get(pk=moduleId)
            
            # Check for uniqueness of (name, unit, input_type) excluding the current instance
            if ModuleChoice.objects.filter(name=name).exclude(pk=moduleId).exists():
                return Response({'error': 'A module with the same name, unit, and input type already exists.'}, status=status.HTTP_400_BAD_REQUEST)
        
        except ModuleChoice.DoesNotExist:
            return Response({'error': 'Complaints module not found.'}, status=status.HTTP_404_NOT_FOUND)
        
        serializer = DynamicModuleSerializer(module, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'results': serializer.data,
                'message': 'Module updated successfully.',
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteDynamicModuleAPI(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    def post(self, request):
        moduleId = request.query_params.get('module')
        try:
            module = ModuleChoice.objects.get(pk=moduleId)
        except ModuleChoice.DoesNotExist:
            return Response({'error': 'Error finding the Module with this id'}, status=status.HTTP_400_BAD_REQUEST)
        
        table_name = f"dynamic_{module.name.lower()}_{moduleId.replace('-', '_')}"
        
         # Step 1: Drop the dynamic table
        with connection.cursor() as cursor:
            try:
                cursor.execute(f'DROP TABLE IF EXISTS "{table_name}" CASCADE;')
            except Exception as e:
                return Response({'error': f'Error deleting table: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        module.delete()
        return Response({'message': 'Module deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)
    

class FetchAllDynamicModuleAPI(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def post(self, request):
        try:
            page = int(request.data.get('page', 1))
            page_size = int(request.data.get('page_size', 10))
            search_query = request.data.get('q', '').strip().lower()
            options = request.data.get('options', {})

            user_id = request.data.get('created_by')
            if not user_id:
                return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)

            filters = Q()

            # Match modules created by the user or by SuperAdmin
            filters &= Q(is_superadmin=True) | Q(created_by=user_id)

            # Add search filter
            if search_query:
                search_filter = (
                    Q(name__icontains=search_query) |
                    Q(value__icontains=search_query) |
                    Q(is_admin__icontains=search_query) |
                    Q(is_superadmin__icontains=search_query) |
                    Q(description__icontains=search_query)
                )
                filters &= search_filter

            module_queryset = ModuleChoice.objects.filter(filters).order_by('name')

            # If page_size is -1, return all without pagination
            if page_size == -1:
                serializer = DynamicModuleSerializer(module_queryset, many=True)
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
            module_page = paginator.get_page(page)

            serializer = DynamicModuleSerializer(module_page, many=True)
            formatted_data = {item['name']: item for item in serializer.data}

            return Response({
                'total_count': paginator.count,
                'pages': paginator.num_pages,
                'page': module_page.number,
                'results': serializer.data,
                'formatted_results': formatted_data,
            }, status=status.HTTP_200_OK)

        except ValueError:
            return Response({'error': 'Invalid page or page_size value'}, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class SwitchDynamicModuleStatusAPIView(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    def post(self, request):
        id = request.data.get('id')
        moduleStatus = request.data.get('status')

        try:
            module = ModuleChoice.objects.get(pk=id)
        except ModuleChoice.DoesNotExist:
            return Response({'error': 'module Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = DynamicModuleSerializer(module, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
