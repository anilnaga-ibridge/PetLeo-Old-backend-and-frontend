import uuid
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db import connection
from rest_framework.parsers import MultiPartParser, FormParser
from django.db.models import Q
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.utils.text import slugify

from SuperAdmin.models import DynamicProperty, DynamicPropertyValue, ModuleChoice
from SuperAdmin.Veterinary.DefaultParamValues.serializers import DynamicPropertyValueSerializer
from SuperAdmin.Veterinary.DynamicProperty.serializers import DynamicPropertySerializer
from SuperAdmin.Veterinary.DynamicModule.serilalizers import DynamicModuleSerializer
from SuperAdmin.utils import export_dynamic_values, import_dynamic_values
from SuperAdmin.models import SuperAdmin
from ServiceProvider.models import MainUser
from SuperAdmin.permissions import IsAuthenticatedOrSuperAdmin, IsSuperAdmin, IsSuperAdminOrActiveMainUser, IsSuperAdminOrVerifiedMainUser



class CreateDefaultValuesForParams(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def post(self, request):
        userId = request.data.get('created_by')
        module_id = request.data.get('module')
        owner_id = request.data.get('owner')
        pet_id = request.data.get('pet')
        property_id = request.data.get('property')
        value = request.data.get('value')
        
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
        
        # Validate module existence
        try:
            module = ModuleChoice.objects.get(id=module_id)
        except ModuleChoice.DoesNotExist:
            return Response({'error': 'Module not found'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Retrieve or create DynamicPropertyInstance
        instance, created = DynamicPropertyValue.objects.get_or_create(
            module=module,
            owner_id=owner_id,
            pet_id=pet_id,
            defaults={'id': uuid.uuid4()}  # Ensure a UUID is set if created
        )
        
        # Prepare data with flags
        mutable_data = request.data.copy()
        mutable_data['is_admin'] = is_admin
        mutable_data['is_superadmin'] = is_superadmin
        
        # Prepare data for serialization
        data = {
            "property": property_id,
            "instance": instance.id,
            "owner": owner_id,
            "value": value
        }
        
        serializer = DynamicPropertyValueSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateDefaultValuesForParams(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def post(self, request):
        
        valueId = request.data.get('id')
        property = request.data.get('property')
        value = request.data.get('value')
        
        if not valueId:
            return Response({'error': 'Value Id is required!'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            property_instance = DynamicProperty.objects.get(pk=property)
            value_instance = DynamicPropertyValue.objects.get(pk=valueId)

            # Check for uniqueness of (name, unit, input_type) excluding the current instance
            if DynamicPropertyValue.objects.filter(value=value).exclude(pk=valueId).exists():
                return Response({'error': 'A Value with the same name, unit, and input type already exists.'}, status=status.HTTP_400_BAD_REQUEST)

        except DynamicProperty.DoesNotExist:
            return Response({'error': 'Missing Property Id.'}, status=status.HTTP_404_NOT_FOUND)
        except DynamicPropertyValue.DoesNotExist:
            return Response({'error': 'Missing Value Id.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = DynamicPropertyValueSerializer(value_instance, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'results': serializer.data,
                'message': 'Value updated successfully.',
            }, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

class DeleteDefaultValuesForParams(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def post(self, request):
        valueId = request.data.get('id')
        property = request.data.get('property')
        
        try:
            value_instance = DynamicPropertyValue.objects.get(pk=valueId)
        except DynamicPropertyValue.DoesNotExist:
            return Response({'error': 'Value does not found!'}, status=status.HTTP_400_BAD_REQUEST)
        
        value_instance.delete()
        return Response({'message': 'Value deleted successfully!'}, status=status.HTTP_204_NO_CONTENT)
    

class FetchValuesByPropertyId(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def post(self, request):
        page = int(request.data.get('page', 1))
        page_size = int(request.data.get('page_size', 10))
        search_query = request.data.get('q', '').strip().lower()
        options = request.data.get('options', {})
        
        propertyId = request.data.get('property')
        if not propertyId:
            return Response({'error': 'Property ID is required.'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            value = DynamicPropertyValue.objects.filter(property=propertyId).order_by('-created_at')
        except DynamicPropertyValue.DoesNotExist:
            return Response({'error': 'No data added yet!'}, status=status.HTTP_204_NO_CONTENT)
        
        user_id = request.data.get('created_by')
        if not user_id:
            return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)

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

        value_instance = value.filter(filters).order_by('-created_at')
        if not value_instance.exists():
            return Response({'error': 'No data added yet!'}, status=status.HTTP_204_NO_CONTENT)
        
        if page_size == -1:
            serializer = DynamicPropertyValueSerializer(value_instance, many=True)
            extracted_data = [
                {
                    # 'module': item['module'],
                    'property': item['property_name'],
                    'value': item['value']
                }
                for item in serializer.data
            ]
            formatted_data = {item['value']: item for item in serializer.data}

            return Response({
                'results': serializer.data,
                'total_count': value_instance.count(),
                'page': 1,
                'pages': 1,
                'formatted_results': formatted_data,
                'extracted_data': extracted_data
               
            }, status=status.HTTP_200_OK)

        # Use many=True since we're serializing a queryset
        # Pagination
        paginator = Paginator(value_instance, page_size)
        module_page = paginator.get_page(page)  # Handles invalid pages

        serializer = DynamicPropertyValueSerializer(value_instance, many=True)
        extracted_data = [
            {
                # 'module': item['module'],
                'property': item['property_name'],
                'value': item['value']
            }
            for item in serializer.data
        ]
        
            
        formatted_data = {item['value']: item for item in serializer.data}

        return Response({
                'total_count': paginator.count,
                'pages': paginator.num_pages,
                'page': module_page.number,  # Ensure correct current page is returned
                'results': serializer.data,
                'formatted_results': formatted_data,
                'extracted_data': extracted_data
                
            }, status=status.HTTP_200_OK)
    

class FetchAllValues(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def post(self, request):
        page_size = int(request.data.get('page_size', 10))
        page = int(request.data.get('page', 1)) 
        try:
            values = DynamicPropertyValue.objects.all().order_by('-created_at')
        except DynamicPropertyValue.DoesNotExist:
            return Response({'message': 'Empty Data'}, status=status.HTTP_204_NO_CONTENT)
        
        # serializer = DynamicPropertyValueSerializer(values, many=True)
        user_id = request.data.get('created_by')
        if not user_id:
            return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)

        filters = Q()

        # Match modules created by the user or by SuperAdmin
        filters &= Q(is_superadmin=True) | Q(created_by=user_id)
        
        if page_size == -1:
            serializer = DynamicPropertyValueSerializer(values, many=True)
            return Response({
                'result': serializer.data,
                'total_count': values.count(),
                'page': 1,
                'pages': 1
            }, status=status.HTTP_200_OK)
        
        paginator = Paginator(values, page_size)
        total_count = paginator.count
        try:
            paginated_users = paginator.page(page)
        except PageNotAnInteger:
            paginated_users = paginator.page(1)
        except EmptyPage:
            paginated_users = paginator.page(paginator.num_pages)
        serializer = DynamicPropertyValueSerializer(paginated_users, many=True)
        return Response({
            'result': serializer.data,
            'total_count': total_count,
            'page': page,
            'pages': paginator.num_pages}, status=status.HTTP_200_OK)


class DynamicPropertyByModuleView(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def post(self, request):
        page_size = int(request.data.get('page_size', 10))
        page = int(request.data.get('page', 1))
        module_id = request.query_params.get('module')
        properties = DynamicProperty.objects.filter(module=module_id).prefetch_related("values")

        if not properties.exists():
            return Response({"message": "No properties found for this module."}, status=status.HTTP_404_NOT_FOUND)

        user_id = request.data.get('created_by')
        if not user_id:
            return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)

        filters = Q()

        # Match modules created by the user or by SuperAdmin
        filters &= Q(is_superadmin=True) | Q(created_by=user_id)
        
        if page_size == -1:
            serializer = DynamicPropertyValueSerializer(properties, many=True)
            return Response({
                'result': serializer.data,
                'total_count': properties.count(),
                'page': 1,
                'pages': 1
            }, status=status.HTTP_200_OK)
            
        # Paginate plans
        paginator = Paginator(properties, page_size)
        try:
            paginated_plans = paginator.page(page)
        except PageNotAnInteger:
            paginated_plans = paginator.page(1)
        except EmptyPage:
            paginated_plans = paginator.page(paginator.num_pages)

        serializer = DynamicPropertySerializer(paginated_plans, many=True)
        return Response({
            'result': serializer.data,
            'total_count': properties.count(),
            'page': 1,
            'pages': 1}, status=status.HTTP_200_OK)


class ModuleWithPropertiesView(APIView):
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def post(self, request):
        module_id = request.query_params.get('module')
        
        user_id = request.data.get('created_by')
        if not user_id:
            return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)

        filters = Q()

        # Match modules created by the user or by SuperAdmin
        filters &= Q(is_superadmin=True) | Q(created_by=user_id)
        
        try:
            module = ModuleChoice.objects.prefetch_related("dynamicproperty_set__values").get(id=module_id)
        except ModuleChoice.DoesNotExist:
            return Response({"message": "Module not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = DynamicModuleSerializer(module)
        return Response(serializer.data, status=status.HTTP_200_OK)
    

class DynamicPropertyExportView(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def post(self, request):
        module_name = request.query_params.get('module_name')
        file_format = request.query_params.get('file_format', 'csv')
        
        if not module_name:
            return Response({'error': 'module_name is required'}, status=status.HTTP_400_BAD_REQUEST)  # noqa: F823
        
        response, error = export_dynamic_values(module_name, file_format)
        if error:
            return Response(error, status=status.HTTP_400_BAD_REQUEST)

        return response # Return file response
    

class DynamicPropertyImportView(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request):
        file = request.FILES.get('file')
        module_name = request.data.get('module_name')

        if not file or not module_name:
            return Response({"error": "File and module_name are required"}, status=400)

        result, success = import_dynamic_values(file, module_name)
        return Response(result, status=201 if success else 400)


class FetchDynamicPrescriptionData(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def get(self, request):
        # pet_id = request.query_params.get("pet_id")
        # if not pet_id:
        #     return Response({"error": "pet_id is required"}, status=400)

        data = {}
        modules = ModuleChoice.objects.filter(is_active=True)

        for module in modules:
            module_fields = []
            props = DynamicProperty.objects.filter(module=module)

            # 1. Try values from DynamicPropertyValue
            for prop in props:
                val_qs = DynamicPropertyValue.objects.filter(property=prop).order_by("-created_at")
                val = val_qs.first().value if val_qs.exists() else None
                module_fields.append({
                    "property_id": str(prop.id),
                    "key": prop.key,
                    "label": prop.name,
                    "value": val,
                    "unit": prop.unit,
                    "input_type": prop.input_type
                })

            # 2. Fallback: Try raw table fetch
            table_values = fetch_dynamic_table_data(module.name, str(module.id))
            for f in module_fields:
                if not f["value"] and f["key"] in table_values:
                    f["value"] = table_values[f["key"]]

            data[module.name] = {
                "module_id": str(module.id),
                "fields": module_fields
            }

        return Response({"modules": data}, status=200)


def fetch_dynamic_table_data(module_name, module_id):
    table_name = f'dynamic_{module_name.lower()}_{module_id.replace("-", "_")}'
    with connection.cursor() as cursor:
        try:
            cursor.execute(f'SELECT * FROM "{table_name}" ORDER BY created_at DESC LIMIT 1')
            row = cursor.fetchone()
            columns = [col[0] for col in cursor.description]
            return dict(zip(columns, row)) if row else {}
        except Exception as e:
            return {}


class IdentifierValuesFromDynamicTable(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    """
    Fetch all values from dynamic tables for properties marked as is_identifier=True,
    including full module details.
    """

    def get(self, request):
        user_id = request.data.get('created_by')
        if not user_id:
            return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)

        filters = Q()

        # Match modules created by the user or by SuperAdmin
        filters &= Q(is_superadmin=True) | Q(created_by=user_id)
        
        identifier_props = DynamicProperty.objects.filter(is_identifier=True).select_related('module')
        result = []

        for prop in identifier_props:
            module = prop.module
            module_slug = slugify(module.name).lower()
            table_name = f'dynamic_{module_slug}_{str(module.id).replace("-", "_")}'
            column_name = prop.key

            try:
                with connection.cursor() as cursor:
                    # Check if table exists
                    cursor.execute("""
                        SELECT EXISTS (
                            SELECT 1
                            FROM information_schema.tables
                            WHERE table_name = %s
                        );
                    """, [table_name])
                    if not cursor.fetchone()[0]:
                        continue  # Skip if table doesn't exist

                    # Check if column exists
                    cursor.execute("""
                        SELECT column_name
                        FROM information_schema.columns
                        WHERE table_name = %s AND column_name = %s;
                    """, [table_name, column_name])
                    if not cursor.fetchone():
                        continue  # Skip if column doesn't exist

                    # Fetch values from dynamic table
                    cursor.execute(f'''
                        SELECT "{column_name}" FROM "{table_name}"
                        WHERE "{column_name}" IS NOT NULL;
                    ''')
                    rows = cursor.fetchall()

                    for row in rows:
                        result.append({
                            "module": {
                                "id": str(module.id),
                                "name": module.name,
                                "value": module.value,
                                "description": module.description,
                                "is_active": module.is_active,
                                "created_by": module.created_by,
                                "is_admin": module.is_admin,
                                "is_superadmin": module.is_superadmin,
                                "created_at": module.created_at,
                                "updated_at": module.updated_at
                            },
                            "table_name": table_name,
                            "property_name": prop.name,
                            "property_key": column_name,
                            "value": row[0]
                        })

            except Exception as e:
                print(f"Error in table '{table_name}' or column '{column_name}':", e)
                continue

        return Response(result, status=status.HTTP_200_OK)
    
    
# class FetchAllDynamicModuleDataAPIView(APIView):
#     """
#     Fetches full dynamic table data per module, includes:
#     - All property values per record
#     - Module metadata
#     - Property metadata including is_identifier
#     """

#     def get(self, request):
#         user_id = request.data.get('created_by')
#         if not user_id:
#             return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)

#         filters = Q()

#         # Match modules created by the user or by SuperAdmin
#         filters &= Q(is_superadmin=True) | Q(created_by=user_id)
        
#         modules = ModuleChoice.objects.filter(is_active=True)
#         response_data = []

#         for module in modules:
#             module_slug = slugify(module.name).lower()
#             table_name = f'dynamic_{module_slug}_{str(module.id).replace("-", "_")}'

#             # Get property metadata
#             properties = DynamicProperty.objects.filter(module=module).only(
#                 'name', 'key', 'is_identifier'
#             )
#             prop_map = {
#                 prop.key: {
#                     "name": prop.name,
#                     "key": prop.key,
#                     "is_identifier": prop.is_identifier
#                 }
#                 for prop in properties
#             }

#             # Check if table exists
#             try:
#                 with connection.cursor() as cursor:
#                     cursor.execute("""
#                         SELECT EXISTS (
#                             SELECT 1 FROM information_schema.tables
#                             WHERE table_name = %s
#                         );
#                     """, [table_name])
#                     if not cursor.fetchone()[0]:
#                         continue  # Skip non-existing tables

#                     # Fetch all rows from the dynamic table
#                     cursor.execute(f'SELECT * FROM "{table_name}";')
#                     columns = [col[0] for col in cursor.description]
#                     rows = cursor.fetchall()

#                     records = []
#                     for row in rows:
#                         record_dict = {}
#                         for col_name, value in zip(columns, row):
#                             prop_meta = prop_map.get(col_name)
#                             if prop_meta:
#                                 record_dict[col_name] = {
#                                     "name": prop_meta["name"],
#                                     "value": value,
#                                     "is_identifier": prop_meta["is_identifier"]
#                                 }
#                             else:
#                                 record_dict[col_name] = {
#                                     "name": col_name,
#                                     "value": value,
#                                     "is_identifier": False
#                                 }
#                         records.append(record_dict)

#                     # Add module-wise
#                     response_data.append({
#                         "module": {
#                             "id": str(module.id),
#                             "name": module.name,
#                             "value": module.value,
#                             "description": module.description,
#                             "is_active": module.is_active,
#                             "created_by": module.created_by,
#                             "is_admin": module.is_admin,
#                             "is_superadmin": module.is_superadmin,
#                             "created_at": module.created_at,
#                             "updated_at": module.updated_at
#                         },
#                         "table_name": table_name,
#                         "records": records
#                     })

#             except Exception as e:
#                 print(f"Error processing module '{module.name}': {e}")
#                 continue

#         return Response(response_data, status=status.HTTP_200_OK)

class FetchAllDynamicModuleDataAPIView(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    """
    Fetches full dynamic table data per module, includes:
    - All property values per record
    - Module metadata
    - Property metadata including is_identifier
    """

    def post(self, request):
        user_id = request.query_params.get('created_by')
        if not user_id:
            return Response({'error': 'created_by (user_id) is required in query params'}, status=status.HTTP_400_BAD_REQUEST)

        filters = Q(is_superadmin=True) | Q(created_by=user_id)

        modules = ModuleChoice.objects.filter(filters, is_active=True)
        response_data = []

        for module in modules:
            module_slug = slugify(module.name).lower()
            table_name = f'dynamic_{module_slug}_{str(module.id).replace("-", "_")}'

            # Get property metadata
            properties = DynamicProperty.objects.filter(module=module).only('name', 'key', 'is_identifier')
            prop_map = {
                prop.key: {
                    "name": prop.name,
                    "key": prop.key,
                    "is_identifier": prop.is_identifier
                }
                for prop in properties
            }

            try:
                with connection.cursor() as cursor:
                    # Check if table exists
                    cursor.execute("""
                        SELECT EXISTS (
                            SELECT 1 FROM information_schema.tables
                            WHERE table_name = %s
                        );
                    """, [table_name])
                    table_exists = cursor.fetchone()[0]

                    if not table_exists:
                        continue

                    # Fetch data from table
                    cursor.execute(f'SELECT * FROM "{table_name}";')
                    columns = [col[0] for col in cursor.description]
                    rows = cursor.fetchall()

                    records = []
                    for row in rows:
                        record_dict = {}
                        for col_name, value in zip(columns, row):
                            prop_meta = prop_map.get(col_name)
                            record_dict[col_name] = {
                                "name": prop_meta["name"] if prop_meta else col_name,
                                "value": value,
                                "is_identifier": prop_meta["is_identifier"] if prop_meta else False
                            }
                        records.append(record_dict)

                    # Collect module data
                    response_data.append({
                        "module": {
                            "id": str(module.id),
                            "name": module.name,
                            "value": module.value,
                            "description": module.description,
                            "is_active": module.is_active,
                            "created_by": str(module.created_by),
                            "is_admin": module.is_admin,
                            "is_superadmin": module.is_superadmin,
                            "created_at": module.created_at,
                            "updated_at": module.updated_at
                        },
                        "table_name": table_name,
                        "records": records
                    })

            except Exception as e:
                print(f"[ERROR] Failed to process module '{module.name}' ({module.id}): {e}")
                continue

        return Response(response_data, status=status.HTTP_200_OK)