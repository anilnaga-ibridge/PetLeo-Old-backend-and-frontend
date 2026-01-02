from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q
from django.utils import timezone
from rest_framework.views import APIView
from django.db.models import Prefetch
from rest_framework.permissions import AllowAny, IsAuthenticated

from ServiceProvider.models import MainUser
from .serializers import PlanSerializer
from Plans.models import PlanChildServicePermission
from StaticServices.models import Services
from StaticServices.serializers import ServicesChoicesSerializer
from rest_framework import status, views
from rest_framework.response import Response
from .models import Plans, ChildServices
from ServiceProvider.utils import get_plan_and_permissions
from SuperAdmin.permissions import IsAuthenticatedOrSuperAdmin, IsSuperAdmin, IsSuperAdminOrActiveMainUser, IsSuperAdminOrVerifiedMainUser
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed


class CreatePlanWithPermissionsView(views.APIView):
    permission_classes = [AllowAny]
    
    def post(self, request, *args, **kwargs):
        role_name = request.data.get('role_name')
        role = request.data.get('role')
        title = request.data.get('title')
        sub_title = request.data.get('sub_title')
        monthlyPrice = request.data.get('monthlyPrice')
        yearlyPrice = request.data.get('yearlyPrice')
        features = request.data.get('features', [])
        description = request.data.get('description')
        coupon_discount = request.data.get('coupon_discount')
        services_data = request.data.get('services', [])

        print('[req.data]:', request.data)
        # Validate the input
        if not role_name:
            return Response({'error': 'Missing required field: role_name.'}, status=status.HTTP_400_BAD_REQUEST)
        if not title:
            return Response({'error': 'Missing required field: title.'}, status=status.HTTP_400_BAD_REQUEST)
        if not services_data:
            return Response({'error': 'Missing required field: services.'}, status=status.HTTP_400_BAD_REQUEST)

        # Check if the role name already exists
        # if Plans.objects.filter(role_name=role_name).exists():
        #     return Response({'error': 'Plan name already exists. Please choose a different role name.'},
        #                     status=status.HTTP_400_BAD_REQUEST)

        try:
            # Create or update the role
            plan, created = Plans.objects.update_or_create(
                role_name=role_name,
                role=role,
                title=title,
                sub_title=sub_title,
                description=description,
                monthlyPrice=monthlyPrice,
                yearlyPrice=yearlyPrice,
                features=features,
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
                    PlanChildServicePermission.objects.update_or_create(
                        plan=plan,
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
                "message": "Plan created or updated successfully with permissions.",
                "plan": PlanSerializer(plan).data
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            # General error handling
            return Response({'error': f"An error occurred: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class UpdatePlanAPIView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        plan_id = request.query_params.get('plan_id')

        if not plan_id:
            return Response({'error': 'Plan ID is required.'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            plan_instance = Plans.objects.get(id=plan_id)
        except Plans.DoesNotExist:
            return Response({'error': 'Plan with the given ID does not exist.'}, status=status.HTTP_404_NOT_FOUND)

        new_role_name = request.data.get('role_name')
        new_title = request.data.get('title')
        new_sub_title = request.data.get('sub_title')
        new_role = request.data.get('role')
        new_monthlyPrice = request.data.get('monthlyPrice')
        new_yearlyPrice = request.data.get('yearlyPrice')
        new_description = request.data.get('description')
        new_coupon_discount = request.data.get('coupon_discount')
        new_features = request.data.get('features')

        if new_role_name and Plans.objects.filter(role_name=new_role_name, title=new_title, sub_title=new_sub_title).exclude(id=plan_id).exists():
            return Response({'error': 'Role name, title and sub-title must be unique.'}, status=status.HTTP_400_BAD_REQUEST)

        if new_role_name:
            plan_instance.role_name = new_role_name
            plan_instance.title = new_title
            plan_instance.sub_title = new_sub_title
            plan_instance.role = new_role
            plan_instance.monthlyPrice = new_monthlyPrice
            plan_instance.yearlyPrice = new_yearlyPrice
            plan_instance.description = new_description
            plan_instance.coupon_discount = new_coupon_discount
            plan_instance.features = new_features
            plan_instance.updatedAt = timezone.now()
            plan_instance.save()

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
                    PlanChildServicePermission.objects.update_or_create(
                        plan=plan_instance,
                        child_service=child_service,
                        defaults=updated_permissions
                    )

        # Return updated plan information
        serializer = PlanSerializer(plan_instance)
        return Response({
            "message": "Plan updated successfully with permissions.",
            "plan": serializer.data
        }, status=status.HTTP_200_OK)


class FetchAllPlansWithDetailsAPIView(APIView):
    permission_classes = [IsSuperAdmin]
    
    def post(self, request):
        # Search filters
        search_query = request.data.get('q', '').strip().lower()
        plan_title = request.data.get('plan')
        role = request.data.get('role')
        status_filter = request.data.get('status')
        page_size = int(request.data.get('page_size', 10))
        page = int(request.data.get('page', 1))
        
        # Construct filters
        filters = Q()
        if plan_title:
            filters &= Q(title=plan_title)
        if role:
            filters &= Q(role=role)
        if status_filter:
            filters &= Q(status=status_filter)
        if search_query:
            filters &= (
                Q(title__icontains=search_query) |
                Q(sub_title__icontains=search_query) |
                Q(status__icontains=search_query) |
                Q(role__icontains=search_query) |
                Q(role_name__icontains=search_query)
                )

        try:
            # Fetch filtered plans
            plans = Plans.objects.filter(filters).order_by('-createdAt')

            # Handle case where no pagination is required
            if page_size == -1:
                plans_data = self._construct_plans_data(plans)
                plan_details = [get_plan_and_permissions(plan) for plan in plans]
                
                return Response({
                    'plans': plans_data,
                    "plan_detail": plan_details,
                    'total_count': len(plans_data),
                    'page': 1,
                    'pages': 1
                }, status=status.HTTP_200_OK)

            # Paginate plans
            paginator = Paginator(plans, page_size)
            try:
                paginated_plans = paginator.page(page)
            except PageNotAnInteger:
                paginated_plans = paginator.page(1)
            except EmptyPage:
                paginated_plans = paginator.page(paginator.num_pages)

            # Construct plans data for paginated results
            plans_data = self._construct_plans_data(paginated_plans)
            plan_details = [get_plan_and_permissions(plan) for plan in paginated_plans]
            return Response({
                'plans': plans_data,
                "plan_detail": plan_details,
                'total_count': paginator.count,
                'page': page,
                'pages': paginator.num_pages
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            # Log the exception for debugging
            print(f"Error in FetchAllPlansWithDetailsAPIView: {str(e)}")
            return Response({
                "error": f"An error occurred: {str(e)}"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def _construct_plans_data(self, plans):
        """
        Helper function to construct plans data with services and permissions.
        """
        plans_data_list = []  # Changed to a list to collect all plan data
        for plan in plans:
            services_data = {}
            plan_services = PlanChildServicePermission.objects.filter(plan=plan).select_related('child_service__service')

            for plan_service in plan_services:
                child_service = plan_service.child_service
                service_name = child_service.service.name
                permission_key = child_service.value

                if service_name not in services_data:
                    services_data[service_name] = {
                        "service": service_name,
                        "permissions": []
                    }

                permission_data = {
                    "name": child_service.name,
                    "value": permission_key,
                    "viewOnly": plan_service.can_view,
                    "viewGlobally": plan_service.can_view_globally,
                    "create": plan_service.can_create,
                    "edit": plan_service.can_edit,
                    "delete": plan_service.can_delete,
                    "add": getattr(plan_service, 'can_add', False)
                }
                services_data[service_name]["permissions"].append(permission_data)

            services_list = list(services_data.values())

            plan_detail = {
                "plan_id": plan.id,
                "title": plan.title,
                "sub_title": plan.sub_title,
                "description": plan.description,
                "monthlyPrice": plan.monthlyPrice,
                "yearlyPrice": plan.yearlyPrice,
                "current": plan.current,
                "coupon_discount": plan.coupon_discount,
                "features": plan.features,
                "role_name": plan.role_name,
                "role": plan.role,
            }

            plan_data = {
                "plan_id": plan.id,
                "role_name": plan.role_name,
                "status": plan.status,
                "services": services_list,
                "plans": plan_detail
            }

            plans_data_list.append(plan_data)  # Append to the list

        return plans_data_list


class DeletePlanAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        # Retrieve the role ID from the query parameters
        plan_id = request.query_params.get('plan_id')

        if not plan_id:
            return Response({'error': 'Plan ID is required.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Retrieve the existing role by its ID
            plan_instance = Plans.objects.get(id=plan_id)
        except Plans.DoesNotExist:
            return Response({'error': 'Plan with the given ID does not exist.'}, status=status.HTTP_404_NOT_FOUND)

        # Check if the role is referenced elsewhere in the database
        # if PlanChildServicePermission.objects.filter(role=role_instance).exists():
        #     return Response({'error': 'Plan is being used in PlanChildServicePermission and cannot be deleted.'},
        #                     status=status.HTTP_403_FORBIDDEN)

        if MainUser.objects.filter(
                plan=plan_instance, currentPlan=plan_instance).exists():  # Replace 'SomeOtherModel' with actual model names
            return Response({'error': "Plan is being used by admins and cannot be deleted."},
                            status=status.HTTP_403_FORBIDDEN)

        # Delete related PlanChildServicePermission entries
        related_permissions = PlanChildServicePermission.objects.filter(plan=plan_instance)
        related_permissions.delete()

        # Delete the role itself
        plan_instance.delete()

        # Success response after deletion
        return Response({
            "message": "Plan and related permissions deleted successfully."
        }, status=status.HTTP_204_NO_CONTENT)


class SwitchPlanStatusAPIView(APIView):
    permission_classes = [AllowAny]
    # allowed_roles = ['superAdmin']
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    def post(self, request):
        plan_id = request.query_params.get('plan_id')
        roleStatus = request.data.get('status')

        try:
            plan = Plans.objects.get(pk=plan_id)
        except Plans.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = PlanSerializer(plan, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class FetchPlansByServiceAPIView(APIView):
    permission_classes=[AllowAny]
    # allowed_roles = ['company', 'superAdmin', 'individual']
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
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
        plans = Plans.objects.filter(services=service)
        if not plans.exists():
            return Response({"error": "No roles found for this service."}, status=status.HTTP_204_NO_CONTENT)

        # Serialize the roles
        serializer = PlanSerializer(plans, many=True)
        response_data = serializer.data

        for plan in response_data:
            service_id = plan.get('services')

            if service_id:
                try:
                    service = Services.objects.get(pk=service_id)
                    service_serializer = ServicesChoicesSerializer(service)
                    plan['servicesData'] = service_serializer.data
                except Services.DoesNotExist:
                    plan['servicesData'] = 'Service Not Found.'

        return Response(response_data, status=status.HTTP_200_OK)


class FetchAllServicesByPlanIdAPIView(APIView):
    permission_classes=[AllowAny]
    # allowed_roles = ['company', 'superAdmin', 'individual']
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    def post(self, request):
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            user_id = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)
        try:
            # user_id = request.query_params.get('pk')
            # plan_id = request.query_params.get('currentPlan')

            if not user_id:
                return Response({'error': 'User ID are required'}, status=status.HTTP_400_BAD_REQUEST)

            try:
                user = MainUser.objects.select_related('currentPlan').get(pk=user_id)
            except MainUser.DoesNotExist:
                return Response({'error': 'Invalid User or Plan ID'}, status=status.HTTP_400_BAD_REQUEST)

            active_sub = user.active_subscription
            if not active_sub or not active_sub.plan:
                return Response({"services": []}, status=status.HTTP_200_OK)

            # Get all allowed permissions with any one permission set to True
            allowed_perms = PlanChildServicePermission.objects.filter(
                plan=active_sub.plan
            ).filter(
                Q(can_view=True) | Q(can_view_globally=True) | Q(can_create=True) |
                Q(can_edit=True) | Q(can_delete=True)
            ).select_related('child_service', 'child_service__service')

            service_map = {}

            for perm in allowed_perms:
                service = perm.child_service.service
                if service.id not in service_map:
                    service_map[service.id] = {
                        "id": service.id,
                        "name": service.name,
                        "display": service.display,
                        "service": service.display,
                        "permissions": []
                    }

                service_map[service.id]["permissions"].append({
                    "id": perm.child_service.id,
                    "name": perm.child_service.name,
                    "value": perm.child_service.value,
                    "can_view": perm.can_view,
                    "can_view_globally": perm.can_view_globally,
                    "can_create": perm.can_create,
                    "can_edit": perm.can_edit,
                    "can_delete": perm.can_delete,
                })

            return Response({"services": list(service_map.values())}, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": f"An error occurred: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class FilterPlansAPIView(APIView):
    permisspermission_classes = [AllowAny]
    # allowed_roles = ['superAdmin']
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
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

        roles = Plans.objects.filter(filters).order_by('id')  # Ensure consistent order for pagination

        # Check if page_size is -1 to fetch all users
        if page_size == -1:
            serializer = PlanSerializer(roles, many=True)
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
        serializer = PlanSerializer(paginated_users, many=True)
        return Response({
            'roles': serializer.data,
            'total_count': total_count,
            'page': paginated_users.number,
            'pages': paginator.num_pages
        }, status=status.HTTP_200_OK)

