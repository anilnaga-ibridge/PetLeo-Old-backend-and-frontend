from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q
from django.utils import timezone
from rest_framework.views import APIView

from ServiceProvider.models import MainUser
from .serializers import RolesSerializer
from RolesAndPermissions.models import RoleChildServicePermission
from StaticServices.models import Services
from StaticServices.serializers import ServicesChoicesSerializer
from rest_framework import status, views
from rest_framework.response import Response
from .models import Roles, ChildServices


class CreateRoleWithPermissionsView(views.APIView):
    def post(self, request, *args, **kwargs):
        role_name = request.data.get('role_name')
        title = request.data.get('title')
        sub_title = request.data.get('sub_title')
        price = request.data.get('price')
        description = request.data.get('description')
        coupon_discount = request.data.get('coupon_discount')
        services_data = request.data.get('services', [])

        # Validate the input
        if not role_name:
            return Response({'error': 'Missing required field: role_name.'}, status=status.HTTP_400_BAD_REQUEST)
        if not title:
            return Response({'error': 'Missing required field: title.'}, status=status.HTTP_400_BAD_REQUEST)
        if not services_data:
            return Response({'error': 'Missing required field: services.'}, status=status.HTTP_400_BAD_REQUEST)

        # Check if the role name already exists
        # if Roles.objects.filter(role_name=role_name).exists():
        #     return Response({'error': 'Role name already exists. Please choose a different role name.'},
        #                     status=status.HTTP_400_BAD_REQUEST)

        try:
            # Create or update the role
            role, created = Roles.objects.update_or_create(
                role_name=role_name,
                title=title,
                sub_title=sub_title,
                description=description,
                price=price,
                coupon_discount=coupon_discount,
                defaults={'updatedAt': timezone.now()}
            )

            # Iterate through the provided services and permissions
            for service_data in services_data:
                service_name = service_data.get('service')
                permissions = service_data.get('permissions', [])

                if not service_name:
                    return Response({'error': f"Service name is missing for {service_data}."},
                                    status=status.HTTP_400_BAD_REQUEST)

                # Process each permission for the service
                for permission_data in permissions:
                    child_service_name = permission_data.get('name')
                    child_service_value = permission_data.get('value')

                    if not all([child_service_name, child_service_value]):
                        return Response({
                            'error': f"Missing name or value for permission in service '{service_name}'."
                        }, status=status.HTTP_400_BAD_REQUEST)

                    # Validate if the child service exists
                    try:
                        child_service = ChildServices.objects.get(name=child_service_name, value=child_service_value)
                    except ChildServices.DoesNotExist:
                        return Response({
                            'error': f"Child service '{child_service_name}' with value '{child_service_value}' does not exist."
                        }, status=status.HTTP_400_BAD_REQUEST)

                    # Assign permissions to the role for the existing child service
                    RoleChildServicePermission.objects.update_or_create(
                        role=role,
                        child_service=child_service,
                        defaults={
                            'can_view': permission_data.get('viewOnly', False),
                            'can_view_globally': permission_data.get('viewGlobally', False),
                            'can_create': permission_data.get('create', False),
                            'can_edit': permission_data.get('edit', False),
                            'can_delete': permission_data.get('delete', False),
                        }
                    )

            # Successful creation or update response
            return Response({
                "message": "Role created or updated successfully with permissions.",
                "role": RolesSerializer(role).data
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            # General error handling
            return Response({'error': f"An error occurred: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class UpdateRoleAPIView(APIView):
    def post(self, request):
        role_id = request.query_params.get('role_id')

        if not role_id:
            return Response({'error': 'Role ID is required.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            role_instance = Roles.objects.get(id=role_id)
        except Roles.DoesNotExist:
            return Response({'error': 'Role with the given ID does not exist.'}, status=status.HTTP_404_NOT_FOUND)

        new_role_name = request.data.get('role_name')

        if new_role_name and Roles.objects.filter(role_name=new_role_name).exclude(id=role_id).exists():
            return Response({'error': 'role_name must be unique.'}, status=status.HTTP_400_BAD_REQUEST)

        if new_role_name:
            role_instance.role_name = new_role_name
            role_instance.updatedAt = timezone.now()
            role_instance.save()

        services_data = request.data.get('services', [])

        for service_data in services_data:
            service_name = service_data.get('service')
            permissions = service_data.get('permissions', [])

            if not service_name:
                return Response({'error': "Service name is missing for one of the items."},
                                status=status.HTTP_400_BAD_REQUEST)

            if not isinstance(permissions, list):
                return Response({'error': "Permissions must be a list."}, status=status.HTTP_400_BAD_REQUEST)

            # Process each permission set in the service
            for permission_set in permissions:
                if not isinstance(permission_set, dict):
                    return Response({'error': "Each permission set must be a dictionary."},
                                    status=status.HTTP_400_BAD_REQUEST)

                # Handle both structures
                permission_entries = []

                # Check if it's the flat structure (direct name/value)
                if 'name' in permission_set and 'value' in permission_set:
                    permission_entries.append(permission_set)
                else:
                    # It's the nested structure
                    for key, value in permission_set.items():
                        if isinstance(value, dict) and 'name' in value and 'value' in value:
                            permission_entries.append(value)

                for permission_data in permission_entries:
                    try:
                        child_service = ChildServices.objects.get(
                            name=permission_data['name'],
                            value=permission_data['value']
                        )
                    except ChildServices.DoesNotExist:
                        print(f"Child service not found: {permission_data['name']}, {permission_data['value']}")
                        continue  # Skip if child service doesn't exist
                    except KeyError:
                        print("Missing name or value in permission data")
                        continue  # Skip if name or value is missing

                    # Update permissions
                    updated_permissions = {
                        'can_view': permission_data.get('viewOnly', False),
                        'can_view_globally': permission_data.get('viewGlobally', False),
                        'can_create': permission_data.get('create', False),
                        'can_edit': permission_data.get('edit', False),
                        'can_delete': permission_data.get('delete', False),
                    }

                    # Assign or update permissions
                    RoleChildServicePermission.objects.update_or_create(
                        role=role_instance,
                        child_service=child_service,
                        defaults=updated_permissions
                    )

        # Return updated role information
        serializer = RolesSerializer(role_instance)
        return Response({
            "message": "Role updated successfully with permissions.",
            "role": serializer.data
        }, status=status.HTTP_200_OK)


class FetchAllRolesWithDetailsAPIView(APIView):
    def post(self, request):
        role_id = request.query_params.get('roleId')
        role_name = request.data.get('roleName')
        status_filter = request.data.get('status')
        page_size = int(request.data.get('page_size', 10))
        page = int(request.data.get('page', 1))

        # Construct filters
        filters = Q()
        if role_id:
            filters &= Q(id=role_id)
        if role_name:
            filters &= Q(role_name=role_name)
        if status_filter:
            filters &= Q(status=status_filter)

        try:
            # Fetch filtered roles
            roles = Roles.objects.filter(filters)

            # Handle case where no pagination is required
            if page_size == -1:
                roles_data = self._construct_roles_data(roles)
                return Response({
                    'roles': roles_data,
                    'total_count': len(roles_data),
                    'page': 1,
                    'pages': 1
                }, status=status.HTTP_200_OK)

            # Paginate roles
            paginator = Paginator(roles, page_size)
            try:
                paginated_roles = paginator.page(page)
            except PageNotAnInteger:
                paginated_roles = paginator.page(1)
            except EmptyPage:
                paginated_roles = paginator.page(paginator.num_pages)

            # Construct roles data for paginated results
            roles_data = self._construct_roles_data(paginated_roles)

            return Response({
                'roles': roles_data,
                'total_count': paginator.count,
                'page': page,
                'pages': paginator.num_pages
            }, status=status.HTTP_200_OK)

        except Exception as e:
            # Log the exception for debugging
            print(f"Error in FetchAllRolesWithDetailsAPIView: {str(e)}")
            return Response({
                "error": f"An error occurred: {str(e)}"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def _construct_roles_data(self, roles):
        """
        Helper function to construct roles data with services and permissions.
        """
        roles_data = []
        for role in roles:
            services_data = {}
            # Fetch related permissions for the role
            role_services = RoleChildServicePermission.objects.filter(role=role).select_related('child_service__service')

            for role_service in role_services:
                child_service = role_service.child_service
                service_name = child_service.service.name
                permission_key = child_service.value

                # Ensure the service is initialized in the dictionary
                if service_name not in services_data:
                    services_data[service_name] = {
                        "service": service_name,
                        "permissions": []
                    }

                # Add permission details
                permission_data = {
                    "name": child_service.name,
                    "value": permission_key,
                    "viewOnly": role_service.can_view,
                    "viewGlobally": role_service.can_view_globally,
                    "create": role_service.can_create,
                    "edit": role_service.can_edit,
                    "delete": role_service.can_delete,
                    "add": getattr(role_service, 'can_add', False)  # Default to False if can_add doesn't exist
                }

                services_data[service_name]["permissions"].append(permission_data)

            # Convert services data to a list of services
            services_list = list(services_data.values())

            plans_data = {
                "title": role.title,
                "sub_title": role.sub_title,
                "description": role.description,
                "price": role.price,
                "coupon_discount": role.coupon_discount,
            }

            # Construct role data
            role_data = {
                "role_id": role.id,
                "role_name": role.role_name,
                "status": role.status,
                # "serial_number": role.serial_number,
                "services": services_list,
                "plans": plans_data
            }

            roles_data.append(role_data)

        return roles_data


class DeleteRoleAPIView(APIView):
    def post(self, request):
        # Retrieve the role ID from the query parameters
        role_id = request.query_params.get('role_id')

        if not role_id:
            return Response({'error': 'Role ID is required.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Retrieve the existing role by its ID
            role_instance = Roles.objects.get(id=role_id)
        except Roles.DoesNotExist:
            return Response({'error': 'Role with the given ID does not exist.'}, status=status.HTTP_404_NOT_FOUND)

        # Check if the role is referenced elsewhere in the database
        # if RoleChildServicePermission.objects.filter(role=role_instance).exists():
        #     return Response({'error': 'Role is being used in RoleChildServicePermission and cannot be deleted.'},
        #                     status=status.HTTP_403_FORBIDDEN)

        if MainUser.objects.filter(
                role=role_instance).exists():  # Replace 'SomeOtherModel' with actual model names
            return Response({'error': 'Role is being used in SomeOtherModel and cannot be deleted.'},
                            status=status.HTTP_403_FORBIDDEN)

        # Delete related RoleChildServicePermission entries
        related_permissions = RoleChildServicePermission.objects.filter(role=role_instance)
        related_permissions.delete()

        # Delete the role itself
        role_instance.delete()

        # Success response after deletion
        return Response({
            "message": "Role and related permissions deleted successfully."
        }, status=status.HTTP_204_NO_CONTENT)


class SwitchRoleStatusAPIView(APIView):
    def post(self, request):
        id = request.query_params.get('id')
        roleStatus = request.data.get('status')

        try:
            role = Roles.objects.get(pk=id)
        except Roles.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = RolesSerializer(role, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class FetchRolesByServiceAPIView(APIView):
    def post(self, request):
        service_name = request.data.get('serviceName')

        if not service_name:
            return Response({"error": "Service name is required."}, status=status.HTTP_400_BAD_REQUEST)

        # Find the service by name
        try:
            service = Services.objects.get(name=service_name)
        except Services.DoesNotExist:
            return Response({"error": "Service not found."}, status=status.HTTP_204_NO_CONTENT)

        # Fetch roles associated with the service
        roles = Roles.objects.filter(services=service)
        if not roles.exists():
            return Response({"error": "No roles found for this service."}, status=status.HTTP_204_NO_CONTENT)

        # Serialize the roles
        serializer = RolesSerializer(roles, many=True)
        response_data = serializer.data

        for role in response_data:
            service_id = role.get('services')

            if service_id:
                try:
                    service = Services.objects.get(pk=service_id)
                    service_serializer = ServicesChoicesSerializer(service)
                    role['servicesData'] = service_serializer.data
                except Services.DoesNotExist:
                    role['servicesData'] = 'Service Not Found.'

        return Response(response_data, status=status.HTTP_200_OK)


class FilterRolesAPIView(APIView):
    def post(self, request):
        role_id = request.query_params.get('roleId')
        service_id = request.data.get('services')
        if not role_id:
            return Response({'error': 'MainUser ID not found'}, status=status.HTTP_400_BAD_REQUEST)

        if not service_id:
            return Response({'error': 'Service Name not found'}, status=status.HTTP_400_BAD_REQUEST)

        role_name = request.data.get('roleName')
        status_filter = request.data.get('status')
        page_size = int(request.data.get('page_size', 10))
        page = int(request.data.get('page', 1))
        filters = Q(id=role_id)  # Filter by main user ID

        if role_name:
            filters &= Q(roleName=role_name)
        if service_id:
            filters &= Q(services=service_id)
        if status_filter:
            filters &= Q(status=status_filter)

        roles = Roles.objects.filter(filters).order_by('id')  # Ensure consistent order for pagination

        # Check if page_size is -1 to fetch all users
        if page_size == -1:
            serializer = RolesSerializer(roles, many=True)
            return Response({
                'roles': serializer.data,
                'total_count': roles.count(),
                'page': 1,
                'pages': 1
            }, status=status.HTTP_200_OK)

        paginator = Paginator(roles, page_size)
        total_count = paginator.count
        try:
            paginated_users = paginator.page(page)
        except PageNotAnInteger:
            paginated_users = paginator.page(1)
        except EmptyPage:
            paginated_users = paginator.page(paginator.num_pages)
        serializer = RolesSerializer(paginated_users, many=True)
        return Response({
            'roles': serializer.data,
            'total_count': total_count,
            'page': paginated_users.number,
            'pages': paginator.num_pages
        }, status=status.HTTP_200_OK)


# class FetchRolesWithServicesAPIView(APIView):
#     def post(self, request):
#         roles = RolesAndPermissions.objects.all().order_by('serial_number')
#         serializer = RolesSerializer(roles, many=True)
#         response_data = serializer.data
#
#         for category in response_data:
#             service_id = category.get('services')
#
#             if service_id:
#                 try:
#                     service = Services.objects.get(pk=service_id)
#                     service_serializer = ServicesChoicesSerializer(service)
#                     category['servicesData'] = service_serializer.data
#                 except Services.DoesNotExist:
#                     category['servicesData'] = 'Service Not Found.'
#
#         return Response(response_data, status=status.HTTP_200_OK)

# class AddRoleAPIView(APIView):
#     def post(self, request):
#         # Retrieve categoryChoiceId and categoryChoices from the request
#         services_choice_id = request.data.get('services')
#         services_choices_str = request.data.get('services', [])
#         services_choices_pks = []
#
#         # Convert categoryChoices from strings to PKs
#         for choice in services_choices_str:
#             try:
#                 services_choice_instance = Services.objects.get(display=choice)
#                 services_choices_str.append(services_choice_instance.pk)
#             except Services.DoesNotExist:
#                 print(f'RoleChoice not found: {choice}')
#                 continue
#
#         # Retrieve the categoryChoiceData instance
#         service_choice_data = None
#         if services_choice_id:
#             try:
#                 service_choice_data = Services.objects.get(pk=services_choice_id)
#             except Services.DoesNotExist:
#                 print(f'RoleChoice not found: {services_choice_id}')
#
#         # Update the request data with the PKs for categoryChoices
#         mutable_data = QueryDict(mutable=True)
#         mutable_data.update(request.data)
#         mutable_data.setlist('Services', services_choices_pks)
#
#         serializer = RolesSerializer(data=mutable_data)
#
#         if serializer.is_valid():
#             serializer.save()
#
#             # If service_choice_data exists, serialize it
#             service_choice_data_response = None
#             if service_choice_data:
#                 service_choice_data_response = ServicesChoicesSerializer(service_choice_data).data
#
#             return Response({
#                 'categoryData': serializer.data,
#                 'Service': service_choice_data_response  # Optional: include categoryChoiceData if available
#             }, status=status.HTTP_201_CREATED)
#
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# class UpdateRoleAPIView(APIView):
#     def post(self, request):
#         # Fetch the ID from the query parameters
#         id = request.query_params.get('id')
#         category_name = request.data.get('categoryName')
#         mainService_id = request.data.get('services')
#         if not id:
#             return Response({'error': 'ID parameter is required.'}, status=status.HTTP_400_BAD_REQUEST)
#
#         if RolesAndPermissions.objects.filter(categoryName=category_name, services=mainService_id).exists():
#             return Response({"error": f"A Vet category with the name '{category_name}' already exists."},
#                             status=status.HTTP_400_BAD_REQUEST)
#
#         try:
#             # Attempt to retrieve the category with the provided ID
#             category = RolesAndPermissions.objects.get(pk=id)
#         except RolesAndPermissions.DoesNotExist:
#             # Return a 404 error if the category is not found
#             return Response({'error': 'Role not found.'}, status=status.HTTP_404_NOT_FOUND)
#
#         try:
#             mainService = Services.objects.get(pk=mainService_id)
#         except Services.DoesNotExist:
#             return Response({'error': 'Service Not found.'})
#
#         # Initialize the serializer with the existing category instance
#         serializer = RolesSerializer(category, data=request.data, partial=True)
#
#         # Check if the serializer is valid and save the updated instance
#         if serializer.is_valid():
#             serializer.save()
#             return Response({'categoryData': serializer.data}, status=status.HTTP_200_OK)
#
#         # Return validation errors if any
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# class DeleteRoleAPIView(APIView):
#     def post(self, request):
#         pk = request.query_params.get('pk')
#         # Fetch the existing RolesAndPermissions instance using the provided primary key
#         role_instance = get_object_or_404(RolesAndPermissions, pk=pk)
#
#         # Delete the role instance
#         role_instance.delete()
#
#         return Response({
#             'message': f'Role with ID {pk} has been deleted successfully.'
#         }, status=status.HTTP_204_NO_CONTENT)
# class CreateRoleWithPermissionsView(views.APIView):
#     def post(self, request, *args, **kwargs):
#         role_name = request.data.get('role_name')
#         services_data = request.data.get('services', [])
#         print('role_name, services_data', role_name, services_data)
#
#         # Validate the input
#         if not role_name:
#             return Response({'error': 'Missing required field: role_name.'}, status=status.HTTP_400_BAD_REQUEST)
#         if not services_data:
#             return Response({'error': 'Missing required field: services.'}, status=status.HTTP_400_BAD_REQUEST)
#
#         # Check if the role name already exists
#         if RolesAndPermissions.objects.filter(role_name=role_name).exists():
#             return Response({'error': 'Role name already exists. Please choose a different role name.'},
#                             status=status.HTTP_400_BAD_REQUEST)
#
#         try:
#             # Create or update the role
#             role, created = RolesAndPermissions.objects.update_or_create(
#                 role_name=role_name,
#                 defaults={'updatedAt': timezone.now()}
#             )
#
#             # Iterate through the provided services and permissions
#             for service_data in services_data:
#                 service_name = service_data.get('service')
#                 permissions = service_data.get('permissions', {})
#
#                 if not service_name:
#                     return Response({'error': "Service name is missing for one of the items."}, status=status.HTTP_400_BAD_REQUEST)
#
#                 # # Check if the service exists
#                 # try:
#                 #     service = Services.objects.get(name=service_name)
#                 # except Services.DoesNotExist:
#                 #     return Response({'error': f"Service '{service_name}' does not exist."}, status=status.HTTP_400_BAD_REQUEST)
#
#                 # Process each permission for the service
#                 for permission_key, permission_data in permissions.items():
#                     child_service_name = permission_data.get('name')
#                     child_service_value = permission_data.get('value')
#
#                     if not child_service_name or not child_service_value:
#                         return Response({
#                             'error': f"Missing name or value for child service in {permission_key}."
#                         }, status=status.HTTP_400_BAD_REQUEST)
#
#                     # Validate if the child service exists
#                     try:
#                         child_service = ChildServices.objects.get(name=child_service_name, value=child_service_value)
#                     except ChildServices.DoesNotExist:
#                         return Response({
#                             'error': f"Child service '{child_service_name}' with value '{child_service_value}' does not exist."
#                         }, status=status.HTTP_400_BAD_REQUEST)
#
#                     # Assign permissions to the role for the existing child service
#                     RoleChildServicePermission.objects.update_or_create(
#                         role=role,
#                         child_service=child_service,
#                         defaults={
#                             'can_view': permission_data.get('viewOnly', False),
#                             'can_view_globally': permission_data.get('viewGlobally', False),
#                             'can_create': permission_data.get('create', False),
#                             'can_edit': permission_data.get('edit', False),
#                             'can_delete': permission_data.get('delete', False),
#                         }
#                     )
#
#             # Successful creation or update response
#             return Response({
#                 "message": "Role created or updated successfully with permissions.",
#                 "role": RolesSerializer(role).data
#             }, status=status.HTTP_201_CREATED)
#
#         except Exception as e:
#             # General error handling
#             return Response({'error': f"An error occurred: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# class CreateRoleWithPermissionsView(views.APIView):
#     def post(self, request, *args, **kwargs):
#         role_name = request.data.get('role_name')
#         services_data = request.data.get('services', [])
#         print('role_name, services_data', role_name, services_data)
#
#         # Validate the input
#         if not role_name:
#             return Response({'error': 'Missing required field: role_name.'}, status=status.HTTP_400_BAD_REQUEST)
#         if not services_data:
#             return Response({'error': 'Missing required field: services.'}, status=status.HTTP_400_BAD_REQUEST)
#
#         # Check if the role name already exists
#         if RolesAndPermissions.objects.filter(role_name=role_name).exists():
#             return Response({'error': 'Role name already exists. Please choose a different role name.'},
#                             status=status.HTTP_400_BAD_REQUEST)
#
#         try:
#             # Create or update the role
#             role, created = RolesAndPermissions.objects.update_or_create(
#                 role_name=role_name,
#                 defaults={'updatedAt': timezone.now()}
#             )
#
#             # Iterate through the provided services and permissions
#             for service_data in services_data:
#                 service_name = service_data.get('service')
#                 permissions = service_data.get('permissions', {})
#
#                 if not service_name:
#                     return Response({'error': f"Service name is missing for {service_data}."}, status=status.HTTP_400_BAD_REQUEST)
#
#                 # Process each permission for the service
#                 for permission_key, permission_data in permissions.items():
#                     child_service_name = permission_data.get('name')
#                     child_service_value = permission_data.get('value')
#
#                     if not all([child_service_name, child_service_value]):
#                         return Response({
#                             'error': f"Missing name or value for permission {permission_key}."
#                         }, status=status.HTTP_400_BAD_REQUEST)
#
#                     # Validate if the child service exists
#                     try:
#                         child_service = ChildServices.objects.get(name=child_service_name, value=child_service_value)
#                     except ChildServices.DoesNotExist:
#                         return Response({
#                             'error': f"Child service '{child_service_name}' with value '{child_service_value}' does not exist."
#                         }, status=status.HTTP_400_BAD_REQUEST)
#
#                     # Assign permissions to the role for the existing child service
#                     RoleChildServicePermission.objects.update_or_create(
#                         role=role,
#                         child_service=child_service,
#                         defaults={
#                             'can_view': permission_data.get('viewOnly', False),
#                             'can_view_globally': permission_data.get('viewGlobally', False),
#                             'can_create': permission_data.get('create', False),
#                             'can_edit': permission_data.get('edit', False),
#                             'can_delete': permission_data.get('delete', False),
#                         }
#                     )
#
#             # Successful creation or update response
#             return Response({
#                 "message": "Role created or updated successfully with permissions.",
#                 "role": RolesSerializer(role).data
#             }, status=status.HTTP_201_CREATED)
#
#         except Exception as e:
#             # General error handling
#             return Response({'error': f"An error occurred: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
# class FetchAllRolesWithDetailsAPIView(APIView):
#     def post(self, request):
#         try:
#             roles = RolesAndPermissions.objects.all()  # Get all roles
#             roles_data = []
#
#             for role in roles:
#                 # Gather service data for each role
#                 services_data = {}
#                 role_services = RoleChildServicePermission.objects.filter(role=role)
#
#                 for role_service in role_services:
#                     child_service = role_service.child_service
#                     service_name = child_service.service.name  # Parent service name
#                     permission_key = child_service.value  # Unique identifier of permission
#
#                     # If the service is not yet in services_data, initialize it
#                     if service_name not in services_data:
#                         services_data[service_name] = {
#                             "service": service_name,
#                             "permissions": {}
#                         }
#
#                     # Populate permissions for the current service
#                     services_data[service_name]["permissions"][permission_key] = {
#                         "name": child_service.name,
#                         "value": child_service.value,
#                         "viewOnly": role_service.can_view,
#                         "viewGlobally": role_service.can_view_globally,
#                         "create": role_service.can_create,
#                         "edit": role_service.can_edit,
#                         "delete": role_service.can_delete,
#                         "add": getattr(role_service, 'can_add', False)  # If 'can_add' is applicable
#                     }
#
#                 # Convert services_data to a list of services
#                 services_list = list(services_data.values())
#
#                 # Gather the role data
#                 role_data = {
#                     "role_id": role.id,
#                     "role_name": role.role_name,
#                     "status": role.status,
#                     "serial_number": role.serial_number,
#                     "services": services_list,
#                 }
#
#                 roles_data.append(role_data)
#
#             # Return all roles with their services and permissions
#             return Response({"roles": roles_data}, status=status.HTTP_200_OK)
#
#         except Exception as e:
#             # Error handling
#             return Response({
#                 "error": f"An error occurred: {str(e)}"
#             }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
# class UpdateRoleAPIView(APIView):
#     def post(self, request):
#         print('request.data', request.data)
#         # Retrieve the role ID from the query parameters
#         role_id = request.query_params.get('role_id')
#
#         if not role_id:
#             return Response({'error': 'Role ID is required.'}, status=status.HTTP_400_BAD_REQUEST)
#
#         try:
#             # Retrieve the existing role by its ID
#             role_instance = RolesAndPermissions.objects.get(id=role_id)
#         except RolesAndPermissions.DoesNotExist:
#             return Response({'error': 'Role with the given ID does not exist.'}, status=status.HTTP_404_NOT_FOUND)
#
#         # Retrieve the new role name from the request data
#         new_role_name = request.data.get('role_name')
#
#         if new_role_name and RolesAndPermissions.objects.filter(role_name=new_role_name).exclude(id=role_id).exists():
#             return Response({'error': 'role_name must be unique.'}, status=status.HTTP_400_BAD_REQUEST)
#
#         # Update the role name if provided
#         if new_role_name:
#             role_instance.role_name = new_role_name
#             role_instance.updatedAt = timezone.now()
#             role_instance.save()
#
#         # Retrieve the services data from the request
#         services_data = request.data.get('services', [])
#
#         for service_data in services_data:
#             service_name = service_data.get('service')
#             permissions = service_data.get('permissions', [])
#
#             if not service_name:
#                 return Response({'error': "Service name is missing for one of the items."},
#                                 status=status.HTTP_400_BAD_REQUEST)
#
#             # Check if the service exists
#             # try:
#             #     service = Services.objects.get(
#             #         display=service_name)  # Use `display` if `service_name` refers to a display name
#             # except Services.DoesNotExist:
#             #     return Response({'error': f"Service '{service_name}' does not exist."},
#             #                     status=status.HTTP_400_BAD_REQUEST)
#
#             # Process each permission for the service
#             for permission_key, permission_data in permissions.items():
#                 child_service_name = permission_data.get('name')
#                 child_service_value = permission_data.get('value')
#
#                 if not child_service_name or not child_service_value:
#                     return Response({
#                         'error': f"Missing name or value for child service in {permission_key}."
#                     }, status=status.HTTP_400_BAD_REQUEST)
#
#                 # Validate if the child service exists
#                 try:
#                     child_service = ChildServices.objects.get(name=child_service_name, value=child_service_value)
#                 except ChildServices.DoesNotExist:
#                     return Response({
#                         'error': f"Child service '{child_service_name}' with value '{child_service_value}' does not exist."
#                     }, status=status.HTTP_400_BAD_REQUEST)
#
#                 # Toggle the permissions dynamically
#                 updated_permissions = {
#                     'can_view': permission_data.get('viewOnly', False),
#                     'can_view_globally': permission_data.get('viewGlobally', False),
#                     'can_create': permission_data.get('create', False),
#                     'can_edit': permission_data.get('edit', False),
#                     'can_delete': permission_data.get('delete', False),
#                 }
#
#                 # Assign or update permissions to the role for the existing child service
#                 RoleChildServicePermission.objects.update_or_create(
#                     role=role_instance,
#                     child_service=child_service,
#                     defaults=updated_permissions
#                 )
#
#         # Return updated role information
#         serializer = RolesSerializer(role_instance)
#         return Response({
#             "message": "Role updated successfully with permissions.",
#             "role": serializer.data
#         }, status=status.HTTP_200_OK)
