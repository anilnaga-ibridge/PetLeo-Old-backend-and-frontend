from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q
from rest_framework.permissions import AllowAny, IsAuthenticated

from SuperAdmin.Veterinary.DynamicProperty.serializers import DynamicPropertySerializer
from SuperAdmin.models import DynamicProperty, ModuleChoice
from SuperAdmin.Veterinary.DynamicModule.serilalizers import DynamicModuleSerializer
from ServiceProvider.models import MainUser
from SuperAdmin.models import SuperAdmin
from SuperAdmin.permissions import IsAuthenticatedOrSuperAdmin, IsSuperAdmin, IsSuperAdminOrActiveMainUser, IsSuperAdminOrVerifiedMainUser


class CreateDynamicPropertyAPI(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def post(self, request):
        userId = request.data.get('created_by')
        name = request.data.get('name')
        module = request.data.get('module')  # Received module name, not ID
        is_identifier = request.data.get('is_identifier')

        if not name or not module:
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
        
        # Check uniqueness
        if DynamicProperty.objects.filter(name=name, module=module, created_by=userId, is_identifier=True).exists():  
            return Response({'error': 'A DynamicProperty with this name and module already exists.'}, status=status.HTTP_400_BAD_REQUEST)

        
        # Check if a primary field already exists for this module
        if str(is_identifier).lower() == "true":
            # Automatically set all previous is_identifier=True fields for the same module to False
            DynamicProperty.objects.filter(module=module, is_identifier=True).update(is_identifier=False)

        #1
        # if str(is_identifier).lower() == "true":
        #     if DynamicProperty.objects.filter(module=module, is_identifier=True).exists():
        #         return Response({
        #             'error': f"A primary field already exists for the module '{module}'. Only one primary field is allowed."
        #         }, status=status.HTTP_400_BAD_REQUEST)
        
         # Prepare data with flags
        mutable_data = request.data.copy()
        mutable_data['is_admin'] = is_admin
        mutable_data['is_superadmin'] = is_superadmin
        mutable_data['is_identifier'] = is_identifier

        serializer = DynamicPropertySerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'results': serializer.data,
                'message': 'DynamicProperty created successfully.'
            }, status=status.HTTP_201_CREATED)

        return Response({'error': 'Error creating the dynamic property. Please try again later!'}, status=status.HTTP_400_BAD_REQUEST)


class UpdateDynamicPropertyAPI(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def post(self, request):
        propertyId = request.query_params.get('propertyId')

        if not propertyId:
            return Response({'error': 'Property ID not found.'}, status=status.HTTP_400_BAD_REQUEST)

        # Make a mutable copy of the incoming data
        mutable_data = request.data.copy()

        # Coerce is_identifier to a proper boolean and assign back
        is_identifier = str(mutable_data.get('is_identifier', 'false')).lower() == 'true'
        mutable_data['is_identifier'] = is_identifier

        try:
            property = DynamicProperty.objects.get(pk=propertyId)

            # Check for uniqueness of (name, module), excluding current instance
            name = mutable_data.get('name')
            module = mutable_data.get('module')
            if DynamicProperty.objects.filter(name=name, module=module).exclude(pk=propertyId).exists():
                return Response(
                    {'error': 'A property with the same name already exists in this module.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # If this property is being set as primary, make others in the module not primary
            if is_identifier:
                DynamicProperty.objects.filter(module=module).exclude(id=property.id).update(is_identifier=False)

        except DynamicProperty.DoesNotExist:
            return Response({'error': 'Property not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = DynamicPropertySerializer(property, data=mutable_data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'results': serializer.data,
                'message': 'Property updated successfully.'
            }, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteDynamicPropertyAPI(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def post(self, request):
        propertyId = request.data.get('propertyId')
        try:
            complaints_property = DynamicProperty.objects.get(pk=propertyId)
        except DynamicProperty.DoesNotExist:
            return Response({'error': 'Error finding the Property with this id'}, status=status.HTTP_400_BAD_REQUEST)
            
        complaints_property.delete()
        return Response({'message': 'Complaints Property deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class FetchAllDynamicPropertiesAPI(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def post(self, request):
        complaints_properties = DynamicProperty.objects.all().order_by('-created_at')
        user_id = request.data.get('created_by')
        if not user_id:
            return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        filters = Q()

        # Match modules created by the user or by SuperAdmin
        filters &= Q(is_superadmin=True) | Q(created_by=user_id)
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
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def post(self, request):
        module = request.data.get('module')
        search_query = request.data.get('q', '').strip().lower()
        units = (request.data.get('units') or "").strip().lower()
        input_types = (request.data.get('input_types') or "").strip().lower()
        tabOptions = request.data.get('tabOptions', {})
        page = request.query_params.get('page', 1)
        page_size = request.query_params.get('page_size', 10)
        
        user_id = request.data.get('created_by')
        if not user_id:
           return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        if not module:
            return Response({'error': 'To get the Data, Please provide the module'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            modulebasedData = DynamicProperty.objects.filter(module=module).order_by('-created_at')
        except DynamicProperty.DoesNotExist:
            return Response({'error': 'Error fetching module based Data.'}, status=status.HTTP_400_BAD_REQUEST)
        
       # Apply search filters
        filters = Q()
        
        # Match modules created by the user or by SuperAdmin
        filters &= Q(is_superadmin=True) | Q(created_by=user_id)

        if search_query:
            filters &= (
                Q(name__icontains=search_query) |
                Q(unit__icontains=search_query) |
                Q(input_type__icontains=search_query) |
                Q(description__icontains=search_query)
            )

        if units:
            filters &= Q(unit__icontains=units)

        if input_types:
            filters &= Q(input_type__icontains=input_types)
            
        modulebasedData = modulebasedData.filter(filters).order_by('-created_at')
        
        if page_size == -1:
             serializer = DynamicPropertySerializer(modulebasedData, many=True)
             return Response({
                'results': serializer.data,
                'total_count': modulebasedData.count(),
                'page': 1,
                'pages': 1
            }, status=status.HTTP_200_OK)
        
        paginator = Paginator(modulebasedData, page_size)
        total_count = paginator.count
        try:
            modulebasedData = paginator.page(page)
        except PageNotAnInteger:
            modulebasedData = paginator.page(1)
        except EmptyPage:
            modulebasedData = paginator.page(paginator.num_pages)
        
        serializer = DynamicPropertySerializer(modulebasedData, many=True)

        return Response({
            'total_count': total_count,
            'page': page,
            'pages': paginator.num_pages,
            'results': serializer.data}, status=status.HTTP_200_OK)
       
       
class SwitchModulePrimaryPropertyAPIView(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def post(self, request):
        property_id = request.query_params.get('propertyId')
        is_identifier = request.data.get('is_identifier')

        if not property_id:
            return Response({'error': 'Property ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            property = DynamicProperty.objects.get(id=property_id)
        except DynamicProperty.DoesNotExist:
            return Response({'error': 'Property not found.'}, status=status.HTTP_404_NOT_FOUND)

        # If user is trying to set this property as primary
        if str(is_identifier).lower() == 'true':
            # Set all other properties in the same module to is_identifier = False
            DynamicProperty.objects.filter(module=property.module).exclude(id=property.id).update(is_identifier=False)

        # Now update the selected property
        serializer = DynamicModuleSerializer(property, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Primary property updated successfully.',
                'result': serializer.data
            }, status=status.HTTP_200_OK)

        return Response({'error': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

