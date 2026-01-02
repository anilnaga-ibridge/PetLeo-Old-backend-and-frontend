from django.utils.text import slugify
from django.db.models import Q, Prefetch
from django.utils import timezone
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from SuperAdmin.models import StaffRoles, StaffRolesAndPermissions
from .serializers import StaffRolesSerializer
from StaticServices.models import ChildServices
from ServiceProvider.models import MainUser
from SuperAdmin.models import SuperAdmin
from Plans.models import PlanChildServicePermission



class CreateRoleAPIView(APIView):
    permission_classes = [AllowAny]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def post(self, request):
        staff_service = request.data.get("staff_service")
        staff_role_name = request.data.get("staff_role_name")
        main_user_role = request.data.get("main_user_role")
        userId = request.data.get("user")
        description = request.data.get("description", "")
        is_default = request.data.get("is_default", False)
        services = request.data.get("services", [])

        if not staff_service or not userId or not staff_role_name:
            return Response({"error": "Role name and user ID are required."}, status=status.HTTP_400_BAD_REQUEST)

        if is_default:
            try:
                super_user = SuperAdmin.objects.get(id=userId)
            except SuperAdmin.DoesNotExist:
                return Response({'error': 'Invalid super user ID!'}, status=status.HTTP_400_BAD_REQUEST)
        else:
            try:
                main_user = MainUser.objects.get(id=userId)
            except MainUser.DoesNotExist:
                return Response({'error': 'Main user does not exist!'}, status=status.HTTP_400_BAD_REQUEST)

            # Validate services and permissions against active plan
            active_services = main_user.get_active_plan_services()
            permitted_child_services = PlanChildServicePermission.objects.filter(
                plan=main_user.active_subscription.plan
            ).values_list('child_service__name', 'child_service__value')

            permitted_set = set(permitted_child_services)

            for service in services:
                for perm in service.get("permissions", []):
                    name = perm.get("name")
                    value = perm.get("value")
                    if not name or not value or (name, value) not in permitted_set:
                        return Response({
                            "error": f"Permission '{name}' with value '{value}' is not allowed by the current plan."
                        }, status=status.HTTP_403_FORBIDDEN)

        # Check if staff_service already exists
        role_exists = StaffRoles.objects.filter(staff_role_name=staff_role_name, user=userId).exists()
        if role_exists:
            return Response({"error": "This staff_service already exists."}, status=status.HTTP_400_BAD_REQUEST)

        # Create staff_service
        role_instance = StaffRoles.objects.create(
            staff_role_name=staff_role_name,
            main_user_role=main_user_role,
            staff_service=staff_service,
            is_default=is_default,
            description=description,
            user=main_user if not is_default else None
        )

        # Add permissions
        for service in services:
            for perm in service.get("permissions", []):
                name = perm.get("name")
                value = perm.get("value")
                try:
                    child_service = ChildServices.objects.get(name=name, value=value)
                except ChildServices.DoesNotExist:
                    return Response({
                        "error": f"Child service '{name}' with value '{value}' not found."
                    }, status=status.HTTP_400_BAD_REQUEST)

                StaffRolesAndPermissions.objects.create(
                    role=role_instance,
                    child_service=child_service,
                    can_view=perm.get("viewOnly", False),
                    can_view_globally=perm.get("viewGlobally", False),
                    can_create=perm.get("create", False),
                    can_edit=perm.get("edit", False),
                    can_delete=perm.get("delete", False)
                )

        return Response({
            "message": "Role created successfully.",
            "data": StaffRolesSerializer(role_instance).data
        }, status=status.HTTP_201_CREATED)
    

class UpdateRoleAPIView(APIView):
    permission_classes = [AllowAny]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes

    def post(self, request):
        role_id = request.query_params.get('role_id')
        staff_service = request.data.get("staff_service")
        staff_role_name = request.data.get("staff_role_name")
        description = request.data.get('description')
        services = request.data.get("services", [])
        
        try:
            role_instance = StaffRoles.objects.get(id=role_id)
        except StaffRoles.DoesNotExist:
            return Response({"error": "Role not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = StaffRolesSerializer(instance=role_instance, data=request.data, context={"request": request})
        if serializer.is_valid():
            role_instance = serializer.save()

        if staff_service and staff_role_name:
            role_instance.staff_role_name = staff_role_name
            role_instance.staff_service = staff_service
            role_instance.description = description
            role_instance.role_value = slugify(staff_service)

        role_instance.updatedAt = timezone.now()
        role_instance.save()

        # Clear old permissions
        StaffRolesAndPermissions.objects.filter(role=role_instance).delete()

        # Add new permissions
        for service in services:
            for perm in service.get("permissions", []):
                name = perm.get("name")
                value = perm.get("value")
                try:
                    child_service = ChildServices.objects.get(name=name, value=value)
                except ChildServices.DoesNotExist:
                    return Response({
                        "error": f"Child service '{name}' with value '{value}' not found."
                    }, status=status.HTTP_400_BAD_REQUEST)

                StaffRolesAndPermissions.objects.create(
                    role=role_instance,
                    child_service=child_service,
                    can_view=perm.get("viewOnly", False),
                    can_view_globally=perm.get("viewGlobally", False),
                    can_create=perm.get("create", False),
                    can_edit=perm.get("edit", False),
                    can_delete=perm.get("delete", False),
                )
        # Set filtered_permissions before serializing response
        role_instance.filtered_permissions = StaffRolesAndPermissions.objects.filter(role=role_instance).select_related('child_service__service')
        
        return Response({
            "message": "Role updated successfully.",
            "data": StaffRolesSerializer(role_instance).data
        }, status=status.HTTP_200_OK)


#1
# class FetchStaffRolesByUserIdAPIView(APIView):
#     def post(self, request):
#         user_id = request.query_params.get('user_id')
#         try:
#             user = MainUser.objects.get(id=user_id)
#         except MainUser.DoesNotExist:
#             return Response({'error': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)

#         roles = StaffRoles.objects.filter(
#             Q(user=user, is_default=False) | Q(is_default=True)
#         ).distinct()

#         # Fetch permissions in bulk for all roles to avoid N+1 queries
#         role_permissions_mapping = {}
#         permissions = StaffRolesAndPermissions.objects.filter(role__in=roles).select_related('child_service__service')

#         for perm in permissions:
#             role_id = perm.role_id
#             if role_id not in role_permissions_mapping:
#                 role_permissions_mapping[role_id] = []
#             role_permissions_mapping[role_id].append(perm)

#         # Attach permissions to each staff_service
#         # for emp_role in roles:
#         #     emp_role.filtered_permissions = role_permissions_mapping.get(emp_role.id, [])
        
#         for staff_service in roles:
#             staff_service.filtered_permissions = role_permissions_mapping.get(staff_service.id, [])

#         serialized = StaffRolesSerializer(roles, many=True)
#         return Response({'roles': serialized.data}, status=status.HTTP_200_OK)

class FetchStaffRolesByUserIdAPIView(APIView):
    permission_classes = [AllowAny]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def post(self, request):
        user_id = request.query_params.get('user_id')
        page_size = int(request.data.get('page_size', -1))
        page = int(request.data.get('page', 1))
        
        try:
            user = MainUser.objects.get(id=user_id)
        except MainUser.DoesNotExist:
            return Response({'error': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)

        roles = StaffRoles.objects.filter(
            Q(user=user, is_default=False) | Q(is_default=True)
        ).distinct()
        
        permissions = StaffRolesAndPermissions.objects.filter(role__in=roles).select_related('child_service__service')

        # Create role -> permissions mapping
        role_permissions_mapping = {}
        for perm in permissions:
            role_id = perm.role_id
            if role_id not in role_permissions_mapping:
                role_permissions_mapping[role_id] = []
            role_permissions_mapping[role_id].append(perm)

        # Attach filtered_permissions to each role
        for role in roles:
            role.filtered_permissions = role_permissions_mapping.get(role.id, [])

        if page_size == -1:
            serialized = StaffRolesSerializer(roles, many=True, context={'request': request})
            return Response({
                'roles': serialized.data,
                'total_count': roles.count(),
                'page': 1,
                'pages': 1
            }, status=status.HTTP_200_OK)

        # Paginate
        paginator = Paginator(roles, page_size)
        total_count = paginator.count
        try:
            paginated_roles = paginator.page(page)
        except PageNotAnInteger:
            paginated_roles = paginator.page(1)
        except EmptyPage:
            paginated_roles = paginator.page(paginator.num_pages)

        # Attach permissions again for paginated data
        for role in paginated_roles:
            role.filtered_permissions = role_permissions_mapping.get(role.id, [])

        serialized = StaffRolesSerializer(paginated_roles, many=True, context={'request': request})
        return Response({
            'roles': serialized.data,
            'total_count': total_count,
            'page': page,
            'pages': paginator.num_pages,
        }, status=status.HTTP_200_OK)


# class FetchStaffRolesByRoleIdAPIView(APIView):
#     def get(self, request):
#         role_id = request.query_params.get('role_id')
#         if not role_id:
#             return Response({"error": "Missing role_id."}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             role_instance = StaffRoles.objects.get(id=role_id)
#         except StaffRoles.DoesNotExist:
#             return Response({"error": "Role not found."}, status=status.HTTP_404_NOT_FOUND)

#         # Fetch and attach permissions
#         permissions = StaffRolesAndPermissions.objects.filter(role=role_instance).select_related('child_service__service')
#         print("DEBUG permission count:", permissions.count())

#         role_instance.filtered_permissions = permissions

#         serializer = StaffRolesSerializer(role_instance, context={"request": request})
#         return Response({
#             "message": "Permissions fetched successfully.",
#             "data": serializer.data
#         }, status=status.HTTP_200_OK)


class FetchStaffRolesByRoleIdAPIView(APIView):
    permission_classes = [AllowAny]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def post(self, request):
        role_id = request.query_params.get('role_id')
        if not role_id:
            return Response({"error": "role_id is required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            role = StaffRoles.objects.get(id=role_id)
        except StaffRoles.DoesNotExist:
            return Response({"error": "Role not found."}, status=status.HTTP_404_NOT_FOUND)

        # Fetch permissions and related child services
        permissions = StaffRolesAndPermissions.objects.filter(role=role).select_related('child_service__service')
        
        # Group by service name
        service_data = {}
        for perm in permissions:
            service_name = perm.child_service.service.name
            if service_name not in service_data:
                service_data[service_name] = {
                    "service": service_name,
                    "permissions": []
                }

            service_data[service_name]["permissions"].append({
                "name": perm.child_service.name,
                "value": perm.child_service.value,
                "viewOnly": perm.can_view,
                "viewGlobally": perm.can_view_globally,
                "create": perm.can_create,
                "edit": perm.can_edit,
                "delete": perm.can_delete
            })
            
        first_res = list(service_data.values())    
        # Flattened data
        flattened_permissions  = []
        for perm in permissions:
            flattened_permissions .append({
                "service": perm.child_service.name,  # Use the child service name as the service name
                "value": perm.child_service.value,
                "permissions": [{
                    "name": perm.child_service.name,
                    "value": perm.child_service.value,
                    "viewOnly": perm.can_view,
                    "viewGlobally": perm.can_view_globally,
                    "create": perm.can_create,
                    "edit": perm.can_edit,
                    "delete": perm.can_delete
                }]
            })
            response_data = {
            "role_id": str(role.id),
            "main_user_role": role.main_user_role,
            "user_id": str(role.user.id) if role.user else None,  # ✅ Corrected here
            "role_value": role.role_value,
            "staff_service": role.staff_service,
            "description": role.description,
            "created_by": str(role.created_by.id) if role.created_by else None,
            "services": flattened_permissions,
            "first_res": first_res,
        }
        return Response({'first_res': first_res,
                         'response_data': response_data,
                         }, status=status.HTTP_200_OK)


class DeleteRoleAPIView(APIView):
    permission_classes = [AllowAny]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def post(self, request):
        role_id = request.query_params.get('role_id')
        try:
            role_instance = StaffRoles.objects.get(id=role_id)
        except StaffRoles.DoesNotExist:
            return Response({"error": "Role not found."}, status=status.HTTP_404_NOT_FOUND)

        # Delete associated permissions
        StaffRolesAndPermissions.objects.filter(role=role_instance).delete()
        # Delete the staff_service
        role_instance.delete()

        return Response({"message": "Role and permissions deleted successfully."}, status=status.HTTP_204_NO_CONTENT)
