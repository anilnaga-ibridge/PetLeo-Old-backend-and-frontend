
from datetime import date, timedelta
from uuid import UUID
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q
from rest_framework.views import APIView
from collections import defaultdict
from django.core.cache import cache

from ServiceProvider.models import MainUser, ClientPlanHistory
from Plans.serializers import PlanSerializer
from Plans.models import PlanChildServicePermission
from rest_framework.response import Response
from rest_framework import status
from Plans.models import Plans
from ServiceProvider.utils import get_plan_and_permissions
from ServiceProvider.verify_otp.serializers import ServiceProviderSerializer
from Subscription.models import Subscription
from django.db import transaction
from .utils import create_employee_instance, EMPLOYEE_MODEL_MAP
from rest_framework.permissions import AllowAny, IsAuthenticated
from SuperAdmin.permissions import IsAuthenticatedOrSuperAdmin, IsSuperAdmin, IsSuperAdminOrActiveMainUser, IsSuperAdminOrVerifiedMainUser
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed


class FetchAllPlansByUserRoleWithDetailsAPIView(APIView):
    permission_classes=[AllowAny]

    def post(self, request):
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            user_id = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)

        # Pagination and search filters request data
        status_filter = request.data.get('status')
        page_size = int(request.data.get('page_size', 10))
        page = int(request.data.get('page', 1))
        plan_title = request.data.get('plan')
        status_filter = request.data.get('status')
        search_query = request.data.get('q', '').strip().lower()
        
        # Get user's current plan ID
        currentPlan_id = None
        if user_id:
            try:
                user = MainUser.objects.get(id=user_id)
                currentPlan_id = user.currentPlan_id  # Assuming the field name is `current_plan_id`
            except MainUser.DoesNotExist:
                currentPlan_id = None

        # Construct filters
        filters = Q()
        if plan_title:
            filters &= Q(currentPlan__title__iexact=plan_title)
        if role:
            filters &= Q(role=role)  # Exact case-insensitive match on role_name
        if status_filter:
            filters &= Q(status=status_filter)
        if search_query:
                filters &= (
                    Q(currentPlan__title__icontains=search_query) |
                    Q(role=search_query) |
                    Q(status__icontains=search_query)
                    )
        try:
            # Fetch filtered plans
            plans = Plans.objects.filter(filters).order_by('title')

            # Handle case where no pagination is required
            if page_size == -1:
                plans_data = self._construct_plans_data(plans)
                plan_details = [get_plan_and_permissions(plan) for plan in plans]
            else:
                # Paginate plans
                paginator = Paginator(plans, page_size)
                try:
                    paginated_plans = paginator.page(page)
                except PageNotAnInteger:
                    paginated_plans = paginator.page(1)
                except EmptyPage:
                    paginated_plans = paginator.page(paginator.num_pages)
                
                plans_data = self._construct_plans_data(paginated_plans)
                plan_details = [get_plan_and_permissions(plan) for plan in paginated_plans]

            # Mark user's current plan as `current: True`
            for plan in plans_data:
                plan["current"] = plan["plan_id"] == currentPlan_id

            return Response({
                'plans': plans_data,
                'plan_detail': plan_details,
                'total_count': len(plans_data) if page_size == -1 else paginator.count,
                'page': 1 if page_size == -1 else page,
                'pages': 1 if page_size == -1 else paginator.num_pages
            }, status=status.HTTP_200_OK)

        except Exception as e:
            print(e)
            # Log the exception for debugging
            return Response({
                "error": f"An error occurred: {str(e)}"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


    def _construct_plans_data(self, plans):
        """
        Helper function to construct plans data with services and permissions.
        """
        plans_data = []
        for plan in plans:
            services_data = {}
            # Fetch related permissions for the plan
            plan_services = PlanChildServicePermission.objects.filter(plan=plan).select_related('child_service__service')

            for plan_service in plan_services:
                child_service = plan_service.child_service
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
                    "viewOnly": plan_service.can_view,
                    "viewGlobally": plan_service.can_view_globally,
                    "create": plan_service.can_create,
                    "edit": plan_service.can_edit,
                    "delete": plan_service.can_delete,
                    "add": getattr(plan_service, 'can_add', False)  # Default to False if can_add doesn't exist
                }

                services_data[service_name]["permissions"].append(permission_data)

            # Convert services data to a list of services
            services_list = list(services_data.values())

            plans_data.append({
                "role": plan.role,
                "role_name": plan.role_name,
                "status": plan.status,
                "services": services_list,
                # "subscription_start_date": plan.subscription_start_date,
                # "subscription_end_date": plan.subscription_end_date,
                # "planPayment": plan.planPayment,
                "plan_id": plan.id,
                    "title": plan.title,
                    "sub_title": plan.sub_title,
                    "description": plan.description,
                    "monthlyPrice": plan.monthlyPrice,
                    "yearlyPrice": plan.yearlyPrice,
                    "current": plan.current,
                    "coupon_discount": plan.coupon_discount,
                    # "subscription_start_date": plan.subscription_start_date,
                    # "subscription_end_date": plan.subscription_end_date,
                    # "planPayment": plan.planPayment,
                    "features": plan.features,
            })

        return plans_data
    

class PlanPurchaseAPIView(APIView):
    permission_classes=[AllowAny]
    
    def create_plan_history(self, user, plan, price, start_date, end_date, payment_mode, transaction_id):
        ClientPlanHistory.objects.create(
            user=user,
            plan=plan,
            start_date=start_date,
            end_date=end_date,
            amount=price,
            status='active',
            payment_mode=payment_mode or 'manual',
            transaction_id=transaction_id or ''
        )

    def _construct_plans_data(self, plans):
        if isinstance(plans, Plans):
            plans = [plans]

        plans_data = []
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

                services_data[service_name]["permissions"].append({
                    "name": child_service.name,
                    "value": permission_key,
                    "viewOnly": plan_service.can_view,
                    "viewGlobally": plan_service.can_view_globally,
                    "create": plan_service.can_create,
                    "edit": plan_service.can_edit,
                    "delete": plan_service.can_delete,
                    "add": getattr(plan_service, 'can_add', False)
                })

            plans_data.append({
                "plan_id": plan.id,
                "role": plan.role,
                "role_name": plan.role_name,
                "status": plan.status,
                "services": list(services_data.values()),
                "plans": {
                    "plan_id": plan.id,
                    "title": plan.title,
                    "sub_title": plan.sub_title,
                    "description": plan.description,
                    "monthlyPrice": plan.monthlyPrice,
                    "yearlyPrice": plan.yearlyPrice,
                    "current": plan.current,
                    "coupon_discount": plan.coupon_discount,
                    "features": plan.features,
                }
            })

        return plans_data

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        # user_id = request.query_params.get('userId')
        plan_payment = request.data.get('planPayment', False)
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            user_role = auth_data['user_role']
            user_id = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)

        try:
            user = MainUser.objects.get(id=user_id)
        except MainUser.DoesNotExist:
            return Response({'error': 'Invalid User ID.'}, status=status.HTTP_404_NOT_FOUND)

        if not (user.is_verified and user.is_allFields_verified):
            return Response({'error': 'User not Verified! Please complete the profile.'},
                            status=status.HTTP_400_BAD_REQUEST)

        role = (user.user_role or "").strip().lower()
        payment_mode = request.data.get('payment_mode', 'manual')
        transaction_id = request.data.get('transaction_id', '')

        if role == 'individual':
            plan_ids = request.data.get('planIds', [])
            if not isinstance(plan_ids, list) or not plan_ids:
                return Response({"error": "planIds must be a non-empty list."}, status=status.HTTP_400_BAD_REQUEST)

            subscribed_plans_data = []
            subscription_ids = []
            invalid_plan_ids = []

            for plan_id in plan_ids:
                try:
                    plan = Plans.objects.get(id=plan_id)
                except Plans.DoesNotExist:
                    invalid_plan_ids.append(plan_id)
                    continue

                # Mark any expired subscriptions for this user+plan
                Subscription.objects.filter(
                    user=user,
                    plan=plan,
                    end_date__lt=date.today(),
                    status='active'
                ).update(status='expired')

                # Check if there's still an active (non-expired) subscription
                has_active = Subscription.objects.filter(
                    user=user,
                    plan=plan,
                    status='active',
                    end_date__gte=date.today()
                ).exists()

                if not has_active:
                    duration = timedelta(days=30 if plan.subscription_type == 'monthly' else 365)
                    start_date = date.today()
                    end_date = start_date + duration
                    price = plan.monthlyPrice if plan.subscription_type == 'monthly' else plan.yearlyPrice

                    subscription = Subscription.objects.create(
                        user=user,
                        plan=plan,
                        price=price,
                        start_date=start_date,
                        end_date=end_date,
                        auto_renew=True
                    )

                    self.create_plan_history(user, plan, price, start_date, end_date, payment_mode, transaction_id)

                    user.plan.add(plan)
                    user.subscriptions.add(subscription)
                    subscription_ids.append(subscription.id)

                # Always ensure employee record exists or is updated
                role_key = (plan.role_name or "").lower()
                if role_key in EMPLOYEE_MODEL_MAP:
                    try:
                        create_employee_instance(role_key, {
                            "user": user,
                            "contact": user.contact,
                            "fullName": user.fullName,
                            "email": user.email
                        })
                    except Exception as e:
                        print(f"[ERROR] Could not create/update employee record for '{role_key}':", e)

                subscribed_plans_data.append(self._construct_plans_data(plan)[0])

            user.planPayment = plan_payment
            user.save()

            return Response({
                "message": "Plans purchased successfully.",
                "data": subscribed_plans_data,
                "subscription_ids": subscription_ids,
                "invalid_plan_ids": invalid_plan_ids
            }, status=status.HTTP_200_OK)

        # === Company purchase flow ===
        plan_id = request.data.get('planId')
        if not plan_id:
            return Response({"error": "Plan ID is required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            plan = Plans.objects.get(id=plan_id)
        except Plans.DoesNotExist:
            return Response({"error": "Invalid Plan ID."}, status=status.HTTP_404_NOT_FOUND)

        if Subscription.objects.filter(user=user, status='active').exists():
            return Response({"message": "You already have an active plan."},
                            status=status.HTTP_208_ALREADY_REPORTED)

        duration = timedelta(days=30 if plan.subscription_type == 'monthly' else 365)
        start_date = date.today()
        end_date = start_date + duration
        price = plan.monthlyPrice if plan.subscription_type == 'monthly' else plan.yearlyPrice

        subscription = Subscription.objects.create(
            user=user,
            plan=plan,
            price=price,
            start_date=start_date,
            end_date=end_date,
            auto_renew=True
        )

        self.create_plan_history(user, plan, price, start_date, end_date, payment_mode, transaction_id)

        user.currentPlan = plan
        user.plan.set([plan])
        user.subscriptions.add(subscription)
        user.planPayment = plan_payment
        user.save()

        plan_details = self._construct_plans_data(plan)
        permissions = PlanChildServicePermission.objects.filter(plan=plan)
        raw_permissions = [
            {
                "child_service": p.child_service.name,
                "can_view": p.can_view,
                "can_view_globally": p.can_view_globally,
                "can_create": p.can_create,
                "can_edit": p.can_edit,
                "can_delete": p.can_delete,
            } for p in permissions
        ]

        return Response({
            "message": "Plan purchased successfully.",
            "data": {
                "plan": PlanSerializer(plan).data,
                "permissions": raw_permissions,
                "plan_details": plan_details
            },
            "subscription_id": subscription.id
        }, status=status.HTTP_200_OK)


class FindUserPlan(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    cache_timeout = 60 * 60 * 24  # 1 day (in seconds)
    
    def _construct_plans_data(self, plans):
        """Helper function to construct plans data with services and permissions."""
        # print(f"[DEBUG] Constructing plans data for: {plans}")
        if isinstance(plans, Plans):  # Handle a single plan
            plans = [plans]  # Convert to a list for consistency

        plans_data = []
        all_services_list = []

        for plan in plans:
            cache_key = f'plan_services_{plan.id}'
            # print(f"[DEBUG] Checking cache for plan services: {cache_key}")
            services_data = cache.get(cache_key)
            
            if not services_data:
                # print(f"[DEBUG] Cache miss - building plan services data for plan {plan.id}")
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
                    }
                    services_data[service_name]["permissions"].append(permission_data)

                # print(f"[DEBUG] Caching plan services data for plan {plan.id}")
                cache.set(cache_key, services_data, self.cache_timeout)

            services_list = list(services_data.values())
            all_services_list.extend(services_list)

            plans_data.append({
                "plan_id": plan.id,
                "role": plan.role,
                "role_name": plan.role_name,
                "status": plan.status,
                "services": services_list,
                "plans": {
                    "plan_id": plan.id,
                    "title": plan.title,
                    "sub_title": plan.sub_title,
                    "description": plan.description,
                    "monthlyPrice": plan.monthlyPrice,
                    "yearlyPrice": plan.yearlyPrice,
                    "current": plan.current,
                    "coupon_discount": plan.coupon_discount,
                    "features": plan.features,
                }
            })

        return plans_data, all_services_list

    def post(self, request):
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            user_id = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)

        # Proceed with existing logic using this `user` instance
        user_data = ServiceProviderSerializer(user).data

        if user.user_role == "company":
            user_plans = user.get_active_plans()
            if not user.currentPlan_id:
                return Response({
                    'services': [],
                    'plan_data': [],
                    'user_data_plans': [],
                    'user_data': user_data,
                    'user_role': user_data.get('user_role'),
                    'userId': user_data.get('id')
                }, status=status.HTTP_201_CREATED)

            try:
                plan = Plans.objects.get(id=user.currentPlan_id)
            except Plans.DoesNotExist:
                return Response({'error': 'Plan details not found!'}, status=status.HTTP_404_NOT_FOUND)

            plans_data, all_services = self._construct_plans_data(plan)
            user_data_plans = get_plan_and_permissions(plan)
            services = user_data_plans.get("services", [])

            return Response({
                'services': services,
                'plan_data': plans_data,
                'user_data_plans': user_data_plans,
                'user_data': user_data,
                'user_role': user_data.get('user_role'),
                'userId': user_data.get('id')
            }, status=status.HTTP_200_OK)

        def is_permission_effective(permission):
            return any([
                permission.get("viewOnly"),
                permission.get("viewGlobally"),
                permission.get("create"),
                permission.get("edit"),
                permission.get("delete")
            ])

        if user.user_role == "individual":
            user_plans = user.get_active_plans()

            if not user_plans.exists():
                return Response({
                    'services': [],
                    'plan_data': [],
                    'user_data_plans': [],
                    'user_data': {**user_data, 'services': []},
                    'user_role': user_data.get('user_role'),
                    'userId': user_data.get('id')
                }, status=status.HTTP_201_CREATED)

            plans_data, _ = self._construct_plans_data(user_plans)

            service_map = defaultdict(lambda: {
                "service": "",
                "value": "",
                "permissions": []
            })

            for plan in user_plans:
                plan_permissions = get_plan_and_permissions(plan)
                for service in plan_permissions.get("services", []):
                    value = service.get("value")
                    if not value:
                        continue

                    service_map[value]["service"] = service.get("service")
                    service_map[value]["value"] = value

                    for permission in service.get("permissions", []):
                        if not is_permission_effective(permission):
                            continue
                        if permission not in service_map[value]["permissions"]:
                            service_map[value]["permissions"].append(permission)

            combined_services = list(service_map.values())
            user_data_with_services = {**user_data, 'services': combined_services}

            return Response({
                'services': combined_services,
                'plan_data': plans_data,
                'user_data_plans': plans_data,
                'user_data': user_data_with_services,
                'user_role': user_data.get('user_role'),
                'userId': user_data.get('id')
            }, status=status.HTTP_200_OK)

       
#1st without decoded token
# class FindUserPlan(APIView):
#     permission_classes=[IsAuthenticatedOrSuperAdmin]
    
#     def _construct_plans_data(self, plans):
#         """
#         Helper function to construct plans data with services and permissions.
#         """
#         if isinstance(plans, Plans):  # Handle a single plan
#             plans = [plans]  # Convert to a list for consistency

#         plans_data = []
#         all_services_list = []

#         for plan in plans:
#             services_data = {}
#             plan_services = PlanChildServicePermission.objects.filter(plan=plan).select_related('child_service__service')

#             for plan_service in plan_services:
#                 child_service = plan_service.child_service
#                 service_name = child_service.service.name
#                 permission_key = child_service.value

#                 if service_name not in services_data:
#                     services_data[service_name] = {
#                         "service": service_name,
#                         "permissions": []
#                     }

#                 permission_data = {
#                     "name": child_service.name,
#                     "value": permission_key,
#                     "viewOnly": plan_service.can_view,
#                     "viewGlobally": plan_service.can_view_globally,
#                     "create": plan_service.can_create,
#                     "edit": plan_service.can_edit,
#                     "delete": plan_service.can_delete,
#                 }
#                 services_data[service_name]["permissions"].append(permission_data)

#             services_list = list(services_data.values())
#             all_services_list.extend(services_list)

#             plans_data.append({
#                 "plan_id": plan.id,
#                 "role": plan.role,
#                 "role_name": plan.role_name,
#                 "status": plan.status,
#                 "services": services_list,
#                 "plans": {
#                     "plan_id": plan.id,
#                     "title": plan.title,
#                     "sub_title": plan.sub_title,
#                     "description": plan.description,
#                     "monthlyPrice": plan.monthlyPrice,
#                     "yearlyPrice": plan.yearlyPrice,
#                     "current": plan.current,
#                     "coupon_discount": plan.coupon_discount,
#                     "features": plan.features,
#                 }
#             })

#         return plans_data, all_services_list

#     def post(self, request):
#         user_id = request.query_params.get('userId', None)
#         if not user_id:
#             return Response({'error': 'userId is required.'}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             # user_uuid = UUID(user_id)  # ⬅️ validate and convert
#             user = MainUser.objects.get(id=user_id)
#         except ValueError:
#             return Response({'error': 'Invalid UUID format.'}, status=status.HTTP_400_BAD_REQUEST)
#         except MainUser.DoesNotExist:
#             return Response({'error': 'User not found!'}, status=status.HTTP_404_NOT_FOUND)
        
#         user_data = ServiceProviderSerializer(user).data

#         # =========================
#         # If user is a company
#         # =========================
#         if user.user_role == "company":
#             user_plans = user.get_active_plans()
#             if not user.currentPlan_id:
#                 return Response({
#                     'services': [],
#                     'plan_data': [],
#                     'user_data_plans': [],
#                     'user_data': user_data,
#                     'user_role': user_data.get('user_role'),
#                     'userId': user_data.get('id')
#                 }, status=status.HTTP_201_CREATED)

#             try:
#                 plan = Plans.objects.get(id=user.currentPlan_id)
#             except Plans.DoesNotExist:
#                 return Response({'error': 'Plan details not found!'}, status=status.HTTP_404_NOT_FOUND)

#             plans_data, all_services = self._construct_plans_data(plan)
#             user_data_plans = get_plan_and_permissions(plan)
#             services = user_data_plans.get("services", [])

#             return Response({
#                 'services': services,
#                 'plan_data': plans_data,
#                 'user_data_plans': user_data_plans,
#                 'user_data': user_data,
#                 'user_role': user_data.get('user_role'),
#                 'userId': user_data.get('id')
#             }, status=status.HTTP_200_OK)

#         def is_permission_effective(permission):
#             """Return True if at least one permission flag is True."""
#             return any([
#                 permission.get("viewOnly"),
#                 permission.get("viewGlobally"),
#                 permission.get("create"),
#                 permission.get("edit"),
#                 permission.get("delete")
#             ])

#         # =========================
#         # If user is a individual
#         # =========================
#         if user.user_role == "individual":
#             # user_plans = user.plan.all()
#             user_plans = user.get_active_plans()

#             if not user_plans.exists():
#                 return Response({
#                     'services': [],
#                     'plan_data': [],
#                     'user_data_plans': [],
#                     'user_data': {**user_data, 'services': []},
#                     'user_role': user_data.get('user_role'),
#                     'userId': user_data.get('id')
#                 }, status=status.HTTP_201_CREATED)

#             plans_data, _ = self._construct_plans_data(user_plans)

#             service_map = defaultdict(lambda: {
#                 "service": "",
#                 "value": "",
#                 "permissions": []
#             })

#             for plan in user_plans:
#                 plan_permissions = get_plan_and_permissions(plan)
#                 for service in plan_permissions.get("services", []):
#                     value = service.get("value")
#                     if not value:
#                         continue

#                     service_map[value]["service"] = service.get("service")
#                     service_map[value]["value"] = value

#                     for permission in service.get("permissions", []):
#                         # Skip if all flags are false
#                         if not is_permission_effective(permission):
#                             continue

#                         # Avoid duplicates
#                         if permission not in service_map[value]["permissions"]:
#                             service_map[value]["permissions"].append(permission)

#             combined_services = list(service_map.values())

#             # Add services to user_data
#             user_data_with_services = {**user_data, 'services': combined_services}

#             return Response({
#                 'services': combined_services,
#                 'plan_data': plans_data,
#                 'user_data_plans': plans_data,
#                 'user_data': user_data_with_services,
#                 'user_role': user_data.get('user_role'),
#                 'userId': user_data.get('id')
#             }, status=status.HTTP_200_OK)

 
# Authentication -data retrival from cache data
# class FindUserPlan(APIView):
#     # permission_classes=[AllowAny]

    # def _construct_plans_data(self, plans):
    #     """Helper function to construct plans data with services and permissions."""
    #     print(f"[DEBUG] Constructing plans data for: {plans}")
    #     if isinstance(plans, Plans):  # Handle a single plan
    #         plans = [plans]  # Convert to a list for consistency

    #     plans_data = []
    #     all_services_list = []

    #     for plan in plans:
    #         cache_key = f'plan_services_{plan.id}'
    #         print(f"[DEBUG] Checking cache for plan services: {cache_key}")
    #         services_data = cache.get(cache_key)
            
    #         if not services_data:
    #             print(f"[DEBUG] Cache miss - building plan services data for plan {plan.id}")
    #             services_data = {}
    #             plan_services = PlanChildServicePermission.objects.filter(plan=plan).select_related('child_service__service')

    #             for plan_service in plan_services:
    #                 child_service = plan_service.child_service
    #                 service_name = child_service.service.name
    #                 permission_key = child_service.value

    #                 if service_name not in services_data:
    #                     services_data[service_name] = {
    #                         "service": service_name,
    #                         "permissions": []
    #                     }

    #                 permission_data = {
    #                     "name": child_service.name,
    #                     "value": permission_key,
    #                     "viewOnly": plan_service.can_view,
    #                     "viewGlobally": plan_service.can_view_globally,
    #                     "create": plan_service.can_create,
    #                     "edit": plan_service.can_edit,
    #                     "delete": plan_service.can_delete,
    #                 }
    #                 services_data[service_name]["permissions"].append(permission_data)

    #             print(f"[DEBUG] Caching plan services data for plan {plan.id}")
    #             cache.set(cache_key, services_data, self.cache_timeout)

    #         services_list = list(services_data.values())
    #         all_services_list.extend(services_list)

    #         plans_data.append({
    #             "plan_id": plan.id,
    #             "role": plan.role,
    #             "role_name": plan.role_name,
    #             "status": plan.status,
    #             "services": services_list,
    #             "plans": {
    #                 "plan_id": plan.id,
    #                 "title": plan.title,
    #                 "sub_title": plan.sub_title,
    #                 "description": plan.description,
    #                 "monthlyPrice": plan.monthlyPrice,
    #                 "yearlyPrice": plan.yearlyPrice,
    #                 "current": plan.current,
    #                 "coupon_discount": plan.coupon_discount,
    #                 "features": plan.features,
    #             }
    #         })

    #     return plans_data, all_services_list

#     def post(self, request):

#         user_id = request.data.get('userId')
        
#         if not user_id:
#             return Response({'error': 'userId is required in request body'}, 
#                           status=status.HTTP_400_BAD_REQUEST)

#         try:
#             user_uuid = UUID(user_id)
            
#             if not request.user.is_authenticated:
#                 return Response({'error': 'Authentication required'}, 
#                               status=status.HTTP_401_UNAUTHORIZED)
            
#             if request.user.id != user_uuid:
#                 return Response({'error': 'Unauthorized access'}, 
#                               status=status.HTTP_403_FORBIDDEN)
            
#             # Check cache first
#             cache_key = f'user_plan_data_{user_id}'
#             cached_response = cache.get(cache_key)
#             if cached_response:
#                 return Response(cached_response)

#             user = MainUser.objects.get(id=user_uuid)

#         except ValueError as ve:
#             return Response({'error': 'Invalid UUID format'}, 
#                           status=status.HTTP_400_BAD_REQUEST)
#         except MainUser.DoesNotExist as dne:
#             return Response({'error': 'User not found'}, 
#                           status=status.HTTP_404_NOT_FOUND)
#         except Exception as e:
#             return Response({'error': 'Internal server error'}, 
#                           status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
#         serializer = ServiceProviderSerializer(user)
#         user_data = serializer.data
        
#         response_data = {
#             'user_data': user_data,
#             'user_role': user_data.get('user_role'),
#             'userId': user_data.get('id')
#         }

#         if user.user_role == "company":
#             if not user.currentPlan_id:
#                 response_data.update({'has_plan': False})
#                 cache.set(cache_key, response_data, self.cache_timeout)
#                 return Response(response_data)

#             try:
#                 plan = Plans.objects.get(id=user.currentPlan_id)
#                 plans_data, all_services = self._construct_plans_data(plan)
#                 user_data_plans = get_plan_and_permissions(plan)
#                 response_data.update({
#                     'has_plan': True,
#                     'services': user_data_plans.get("services", []),
#                     'plan_data': plans_data,
#                     'user_data_plans': user_data_plans
#                 })
#             except Plans.DoesNotExist:
#                 return Response({'error': 'Plan details not found!'}, 
#                               status=status.HTTP_404_NOT_FOUND)

#         elif user.user_role == "individual":
#             user_plans = user.get_active_plans()
#             if not user_plans.exists():
#                 response_data.update({'has_plan': False})
#                 cache.set(cache_key, response_data, self.cache_timeout)
#                 return Response(response_data)

#             plans_data, _ = self._construct_plans_data(user_plans)
#             service_map = defaultdict(lambda: {
#                 "service": "",
#                 "value": "",
#                 "permissions": []
#             })

#             for plan in user_plans:
#                 plan_permissions = get_plan_and_permissions(plan)
#                 for service in plan_permissions.get("services", []):
#                     value = service.get("value")
#                     if not value:
#                         continue

#                     service_map[value]["service"] = service.get("service")
#                     service_map[value]["value"] = value

#                     for permission in service.get("permissions", []):
#                         if any([permission.get("viewOnly"), permission.get("viewGlobally"),
#                                permission.get("create"), permission.get("edit"), permission.get("delete")]):
#                             if permission not in service_map[value]["permissions"]:
#                                 service_map[value]["permissions"].append(permission)

#             combined_services = list(service_map.values())
#             response_data.update({
#                 'has_plan': True,
#                 'services': combined_services,
#                 'plan_data': plans_data,
#                 'user_data_plans': plans_data,
#                 'user_data': {**user_data, 'services': combined_services}
#             })

#         cache.set(cache_key, response_data, self.cache_timeout)
        
#         return Response(response_data)

# 2
# class PlanPurchaseAPIView(APIView):
#     def create_plan_history(self, user, plan, price, start_date, end_date, payment_mode, transaction_id):
#         ClientPlanHistory.objects.create(
#             user=user,
#             plan=plan,
#             start_date=start_date,
#             end_date=end_date,
#             amount=price,
#             status='active',
#             payment_mode=payment_mode or 'manual',
#             transaction_id=transaction_id or ''
#         )

#     def _construct_plans_data(self, plans):
#         if isinstance(plans, Plans):
#             plans = [plans]

#         plans_data = []
#         for plan in plans:
#             services_data = {}
#             plan_services = PlanChildServicePermission.objects.filter(plan=plan).select_related('child_service__service')

#             for plan_service in plan_services:
#                 child_service = plan_service.child_service
#                 service_name = child_service.service.name
#                 permission_key = child_service.value

#                 if service_name not in services_data:
#                     services_data[service_name] = {
#                         "service": service_name,
#                         "permissions": []
#                     }

#                 services_data[service_name]["permissions"].append({
#                     "name": child_service.name,
#                     "value": permission_key,
#                     "viewOnly": plan_service.can_view,
#                     "viewGlobally": plan_service.can_view_globally,
#                     "create": plan_service.can_create,
#                     "edit": plan_service.can_edit,
#                     "delete": plan_service.can_delete,
#                     "add": getattr(plan_service, 'can_add', False)
#                 })

#             plans_data.append({
#                 "plan_id": plan.id,
#                 "role": plan.role,
#                 "role_name": plan.role_name,
#                 "status": plan.status,
#                 "services": list(services_data.values()),
#                 "plans": {
#                     "plan_id": plan.id,
#                     "title": plan.title,
#                     "sub_title": plan.sub_title,
#                     "description": plan.description,
#                     "monthlyPrice": plan.monthlyPrice,
#                     "yearlyPrice": plan.yearlyPrice,
#                     "current": plan.current,
#                     "coupon_discount": plan.coupon_discount,
#                     "features": plan.features,
#                 }
#             })

#         return plans_data

#     @transaction.atomic
#     def post(self, request, *args, **kwargs):
#         user_id = request.query_params.get('userId')
#         plan_payment = request.data.get('planPayment', False)
#         print('user_id, plan_payment', user_id, plan_payment)

#         if not user_id:
#             return Response({'error': 'User ID is required.'}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             user = MainUser.objects.get(id=user_id)
#         except MainUser.DoesNotExist:
#             return Response({'error': 'Invalid User ID.'}, status=status.HTTP_404_NOT_FOUND)

#         if not (user.is_verified and user.is_allFields_verified):
#             return Response({'error': 'User not Verified! Please complete the profile.'},
#                             status=status.HTTP_400_BAD_REQUEST)

#         role = (user.user_role or "").strip().lower()
#         payment_mode = request.data.get('payment_mode', 'manual')
#         transaction_id = request.data.get('transaction_id', '')
#         print('role, payment_mode, transacton_id:', role, payment_mode, transaction_id)
#         # if role == 'individual':
#         #     plan_ids = request.data.get('planIds', [])
#         #     print('plan_ids:', plan_ids)
            
#         #     if not isinstance(plan_ids, list) or not plan_ids:
#         #         return Response({"error": "planIds must be a non-empty list."}, status=status.HTTP_400_BAD_REQUEST)

#         #     subscribed_plans_data = []
#         #     subscription_ids = []
#         #     invalid_plan_ids = []

#         #     for plan_id in plan_ids:
#         #         try:
#         #             plan = Plans.objects.get(id=plan_id)
#         #         except Plans.DoesNotExist:
#         #             invalid_plan_ids.append(plan_id)
#         #             continue

#         #         # Skip if already subscribed
#         #         if Subscription.objects.filter(user=user, plan=plan, status='active').exists():
#         #             continue

#         #         # Create subscription
#         #         duration = timedelta(days=30 if plan.subscription_type == 'monthly' else 365)
#         #         start_date = date.today()
#         #         end_date = start_date + duration
#         #         price = plan.monthlyPrice if plan.subscription_type == 'monthly' else plan.yearlyPrice

#         #         subscription = Subscription.objects.create(
#         #             user=user,
#         #             plan=plan,
#         #             price=price,
#         #             start_date=start_date,
#         #             end_date=end_date,
#         #             auto_renew=True
#         #         )

#         #         self.create_plan_history(user, plan, price, start_date, end_date, payment_mode, transaction_id)

#         #         user.plan.add(plan)
#         #         user.subscriptions.add(subscription)

#         #         role_key = (plan.role_name or "").lower()
#         #         if role_key in EMPLOYEE_MODEL_MAP:
#         #             try:
#         #                 create_employee_instance(role_key, {
#         #                     "user": user,
#         #                     "contact": user.contact,
#         #                     "fullName": user.fullName,
#         #                     "email": user.email
#         #                 })
#         #             except Exception as e:
#         #                 print(f"[ERROR] Could not create employee record for '{role_key}':", e)

#         #         subscribed_plans_data.append(self._construct_plans_data(plan)[0])
#         #         subscription_ids.append(subscription.id)

#         #     user.planPayment = plan_payment
#         #     user.save()

#         #     return Response({
#         #         "message": "Plans purchased successfully.",
#         #         "data": subscribed_plans_data,
#         #         "subscription_ids": subscription_ids,
#         #         "invalid_plan_ids": invalid_plan_ids
#         #     }, status=status.HTTP_200_OK)
#         if role == 'individual':
#             plan_ids = request.data.get('planIds', [])
#             print('plan_ids:', plan_ids)

#             if not isinstance(plan_ids, list) or not plan_ids:
#                 return Response({"error": "planIds must be a non-empty list."}, status=status.HTTP_400_BAD_REQUEST)

#             subscribed_plans_data = []
#             subscription_ids = []
#             invalid_plan_ids = []

#             for plan_id in plan_ids:
#                 try:
#                     plan = Plans.objects.get(id=plan_id)
#                 except Plans.DoesNotExist:
#                     invalid_plan_ids.append(plan_id)
#                     continue

#                 role_key = (plan.role_name or "").lower()
#                 subscription = Subscription.objects.filter(user=user, plan=plan, status='active').first()

#                 if not subscription:
#                     # Create new subscription
#                     duration = timedelta(days=30 if plan.subscription_type == 'monthly' else 365)
#                     start_date = date.today()
#                     end_date = start_date + duration
#                     price = plan.monthlyPrice if plan.subscription_type == 'monthly' else plan.yearlyPrice

#                     subscription = Subscription.objects.create(
#                         user=user,
#                         plan=plan,
#                         price=price,
#                         start_date=start_date,
#                         end_date=end_date,
#                         auto_renew=True
#                     )

#                     self.create_plan_history(user, plan, price, start_date, end_date, payment_mode, transaction_id)

#                     user.plan.add(plan)
#                     user.subscriptions.add(subscription)
#                     subscription_ids.append(subscription.id)
#                 else:
#                     # Skip subscription creation but ensure we don't duplicate ID
#                     print(f"[INFO] Subscription already exists for plan {plan_id} and user {user.id}")

#                 # Ensure employee model instance is created or updated
#                 if role_key in EMPLOYEE_MODEL_MAP:
#                     try:
#                         create_employee_instance(role_key, {
#                             "user": user,
#                             "contact": user.contact,
#                             "fullName": user.fullName,
#                             "email": user.email
#                         })
#                     except Exception as e:
#                         print(f"[ERROR] Could not create employee record for '{role_key}':", e)

#                 # Always include plan data (construct it outside the condition)
#                 subscribed_plans_data.append(self._construct_plans_data(plan)[0])

#             user.planPayment = plan_payment
#             user.save()

#             return Response({
#                 "message": "Plans purchased successfully.",
#                 "data": subscribed_plans_data,
#                 "subscription_ids": subscription_ids,
#                 "invalid_plan_ids": invalid_plan_ids
#             }, status=status.HTTP_200_OK)

#         else:
#             # Company purchase flow
#             plan_id = request.data.get('planId')
#             if not plan_id:
#                 return Response({"error": "Plan ID is required."}, status=status.HTTP_400_BAD_REQUEST)

#             try:
#                 plan = Plans.objects.get(id=plan_id)
#             except Plans.DoesNotExist:
#                 return Response({"error": "Invalid Plan ID."}, status=status.HTTP_404_NOT_FOUND)

#             if Subscription.objects.filter(user=user, status='active').exists():
#                 return Response({"message": "You already have an active plan."},
#                                 status=status.HTTP_208_ALREADY_REPORTED)

#             # Create subscription
#             duration = timedelta(days=30 if plan.subscription_type == 'monthly' else 365)
#             start_date = date.today()
#             end_date = start_date + duration
#             price = plan.monthlyPrice if plan.subscription_type == 'monthly' else plan.yearlyPrice

#             subscription = Subscription.objects.create(
#                 user=user,
#                 plan=plan,
#                 price=price,
#                 start_date=start_date,
#                 end_date=end_date,
#                 auto_renew=True
#             )

#             self.create_plan_history(user, plan, price, start_date, end_date, payment_mode, transaction_id)

#             user.currentPlan = plan
#             user.plan.set([plan])
#             user.subscriptions.add(subscription)
#             user.planPayment = plan_payment
#             user.save()

#             plan_details = self._construct_plans_data(plan)

#             permissions = PlanChildServicePermission.objects.filter(plan=plan)
#             raw_permissions = [
#                 {
#                     "child_service": p.child_service.name,
#                     "can_view": p.can_view,
#                     "can_view_globally": p.can_view_globally,
#                     "can_create": p.can_create,
#                     "can_edit": p.can_edit,
#                     "can_delete": p.can_delete,
#                 } for p in permissions
#             ]

#             return Response({
#                 "message": "Plan purchased successfully.",
#                 "data": {
#                     "plan": PlanSerializer(plan).data,
#                     "permissions": raw_permissions,
#                     "plan_details": plan_details
#                 },
#                 "subscription_id": subscription.id
#             }, status=status.HTTP_200_OK)

# 1
# class PlanPurchaseAPIView(APIView):
#     def create_plan_history(self, user, plan, price, payment_mode, transaction_id):

#         duration = timedelta(days=30 if plan.subscription_type == 'monthly' else 365)
#         ClientPlanHistory.objects.create(
#             user=user,
#             plan=plan,
#             start_date=date.today(),
#             end_date=date.today() + duration,
#             amount=price,
#             status='active',
#             payment_mode=payment_mode,
#             transaction_id=transaction_id,
#         )
        
#     def _construct_plans_data(self, plans):
#         if isinstance(plans, Plans):
#             plans = [plans]

#         plans_data = []
#         for plan in plans:
#             services_data = {}
#             plan_services = PlanChildServicePermission.objects.filter(plan=plan).select_related('child_service__service')

#             for plan_service in plan_services:
#                 child_service = plan_service.child_service
#                 service_name = child_service.service.name
#                 permission_key = child_service.value

#                 if service_name not in services_data:
#                     services_data[service_name] = {
#                         "service": service_name,
#                         "permissions": []
#                     }

#                 services_data[service_name]["permissions"].append({
#                     "name": child_service.name,
#                     "value": permission_key,
#                     "viewOnly": plan_service.can_view,
#                     "viewGlobally": plan_service.can_view_globally,
#                     "create": plan_service.can_create,
#                     "edit": plan_service.can_edit,
#                     "delete": plan_service.can_delete,
#                     "add": getattr(plan_service, 'can_add', False)
#                 })

#             plans_data.append({
#                 "plan_id": plan.id,
#                 "role": plan.role,
#                 "role_name": plan.role_name,
#                 "status": plan.status,
#                 "services": list(services_data.values()),
#                 "plans": {
#                     "plan_id": plan.id,
#                     "title": plan.title,
#                     "sub_title": plan.sub_title,
#                     "description": plan.description,
#                     "monthlyPrice": plan.monthlyPrice,
#                     "yearlyPrice": plan.yearlyPrice,
#                     "current": plan.current,
#                     "coupon_discount": plan.coupon_discount,
#                     "features": plan.features,
#                 }
#             })

#         return plans_data

#     @transaction.atomic
#     def post(self, request, *args, **kwargs):
#         user_id = request.query_params.get('userId')
#         plan_payment = request.data.get('planPayment', False)

#         if not user_id:
#             return Response({'error': 'User ID is required.'}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             user = MainUser.objects.get(id=user_id)
#         except MainUser.DoesNotExist:
#             return Response({'error': 'Invalid User ID.'}, status=status.HTTP_404_NOT_FOUND)

#         if not (user.is_verified and user.is_allFields_verified):
#             return Response({'error': 'User not Verified! Please complete the profile.'},
#                             status=status.HTTP_400_BAD_REQUEST)

#         role = (user.user_role or "").strip().lower()

#         if role == 'individual':
#             plan_ids = request.data.get('planIds', [])
#             if not isinstance(plan_ids, list) or not plan_ids:
#                 return Response({"error": "planIds must be a non-empty list."}, status=status.HTTP_400_BAD_REQUEST)

#             subscribed_plans_data = []
#             subscription_ids = []
#             invalid_plan_ids = []

#             for plan_id in plan_ids:
#                 try:
#                     plan = Plans.objects.get(id=plan_id)
#                 except Plans.DoesNotExist:
#                     invalid_plan_ids.append(plan_id)
#                     continue

#                 # Avoid duplicate active subscriptions
#                 if Subscription.objects.filter(user=user, plan=plan, status='active').exists():
#                     continue

#                 price = plan.monthlyPrice if plan.subscription_type == 'monthly' else plan.yearlyPrice

#                 subscription = Subscription.objects.create(
#                     user=user,
#                     plan=plan,
#                     price=price,
#                     auto_renew=True,  # Default, you can allow user to choose
#                 )
                
#                 self.create_plan_history(user, plan, price, request.data.get('payment_mode'), request.data.get('transaction_id'))

#                 user.plan.add(plan)
#                 user.subscriptions.add(subscription)

#                 role_key = (plan.role_name or "").lower()
#                 if role_key in EMPLOYEE_MODEL_MAP:
#                     try:
#                         create_employee_instance(role_key, {
#                             "user": user,
#                             "contact": user.contact,
#                             "fullName": user.fullName,
#                             "email": user.email
#                         })
#                     except Exception as e:
#                         print(f"[ERROR] Could not create employee record for '{role_key}':", e)

#                 subscribed_plans_data.append(self._construct_plans_data(plan)[0])
#                 subscription_ids.append(subscription.id)

#             user.planPayment = plan_payment
#             user.save()

#             return Response({
#                 "message": "Plans purchased successfully.",
#                 "data": subscribed_plans_data,
#                 "subscription_ids": subscription_ids,
#                 "invalid_plan_ids": invalid_plan_ids
#             }, status=status.HTTP_200_OK)

#         else:
#             # Company flow
#             plan_id = request.data.get('planId')
#             if not plan_id:
#                 return Response({"error": "Plan ID is required."}, status=status.HTTP_400_BAD_REQUEST)

#             try:
#                 plan = Plans.objects.get(id=plan_id)
#             except Plans.DoesNotExist:
#                 return Response({"error": "Invalid Plan ID."}, status=status.HTTP_404_NOT_FOUND)

#             if Subscription.objects.filter(user=user, status='active').exists():
#                 return Response({"message": "You already have an active plan."},
#                                 status=status.HTTP_208_ALREADY_REPORTED)

#             price = plan.monthlyPrice if plan.subscription_type == 'monthly' else plan.yearlyPrice

#             subscription = Subscription.objects.create(
#                 user=user,
#                 plan=plan,
#                 price=price,
#                 auto_renew=True,
#             )
            
#             self.create_plan_history(user, plan, price, request.data.get('payment_mode'), request.data.get('transaction_id'))


#             user.currentPlan = plan
#             user.plan.set([plan])
#             user.subscriptions.add(subscription)
#             user.planPayment = plan_payment
#             user.save()

#             plan_details = self._construct_plans_data(plan)

#             permissions = PlanChildServicePermission.objects.filter(plan=plan)
#             raw_permissions = [
#                 {
#                     "child_service": p.child_service.name,
#                     "can_view": p.can_view,
#                     "can_view_globally": p.can_view_globally,
#                     "can_create": p.can_create,
#                     "can_edit": p.can_edit,
#                     "can_delete": p.can_delete,
#                 } for p in permissions
#             ]

#             return Response({
#                 "message": "Plan purchased successfully.",
#                 "data": {
#                     "plan": PlanSerializer(plan).data,
#                     "permissions": raw_permissions,
#                     "plan_details": plan_details
#                 },
#                 "subscription_id": subscription.id
#             }, status=status.HTTP_200_OK)


# class PlanPurchaseAPIView(APIView):
#     def _construct_plans_data(self, plans):
#         if isinstance(plans, Plans):
#             plans = [plans]

#         plans_data = []
#         for plan in plans:
#             services_data = {}
#             plan_services = PlanChildServicePermission.objects.filter(plan=plan).select_related('child_service__service')

#             for plan_service in plan_services:
#                 child_service = plan_service.child_service
#                 service_name = child_service.service.name
#                 permission_key = child_service.value

#                 if service_name not in services_data:
#                     services_data[service_name] = {
#                         "service": service_name,
#                         "permissions": []
#                     }

#                 permission_data = {
#                     "name": child_service.name,
#                     "value": permission_key,
#                     "viewOnly": plan_service.can_view,
#                     "viewGlobally": plan_service.can_view_globally,
#                     "create": plan_service.can_create,
#                     "edit": plan_service.can_edit,
#                     "delete": plan_service.can_delete,
#                     "add": getattr(plan_service, 'can_add', False)
#                 }
#                 services_data[service_name]["permissions"].append(permission_data)

#             services_list = list(services_data.values())

#             plans_data.append({
#                 "plan_id": plan.id,
#                 "role": plan.role,
#                 "role_name": plan.role_name,
#                 "status": plan.status,
#                 "services": services_list,
#                 "plans": {
#                     "plan_id": plan.id,
#                     "title": plan.title,
#                     "sub_title": plan.sub_title,
#                     "description": plan.description,
#                     "monthlyPrice": plan.monthlyPrice,
#                     "yearlyPrice": plan.yearlyPrice,
#                     "current": plan.current,
#                     "coupon_discount": plan.coupon_discount,
#                     "features": plan.features,
#                 }
#             })
#         return plans_data

#     def post(self, request, *args, **kwargs):
#         user_id = request.query_params.get('userId')
#         plan_payment = request.data.get('planPayment', False)

#         if not user_id:
#             return Response({'error': 'User ID is required.'}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             user = MainUser.objects.get(id=user_id)
#         except MainUser.DoesNotExist:
#             return Response({'error': 'Invalid User ID.'}, status=status.HTTP_404_NOT_FOUND)

#         if not (user.is_verified and user.is_allFields_verified):
#             return Response({'error': 'User not Verified! Please Complete the User profile to choose a plan'},
#                             status=status.HTTP_400_BAD_REQUEST)

#         normalized_role = user.user_role.strip().lower() if user.user_role else None

#         if normalized_role == 'individual':
#             plan_ids = request.data.get('planIds', [])
#             if not isinstance(plan_ids, list) or not plan_ids:
#                 return Response({"error": "planIds must be a non-empty list."}, status=status.HTTP_400_BAD_REQUEST)

#             subscribed_plans_data = []
#             subscription_ids = []

#             for plan_id in plan_ids:
#                 try:
#                     plan = Plans.objects.get(id=plan_id)
#                 except Plans.DoesNotExist:
#                     continue  # Skip invalid plan IDs

#                 # Check if user already has this plan
#                 if Subscription.objects.filter(user=user, plan=plan, status='active').exists():
#                     continue  # Skip already active plans

#                 subscription = Subscription.objects.create(
#                     user=user,
#                     plan=plan,
#                     status='active',
#                     price=plan.monthlyPrice if plan.subscription_type == 'monthly' else plan.yearlyPrice
#                 )
#                 user.plan.add(plan)
#                 user.subscriptions.add(subscription)
                

#                 # 🟢 Create employee record based on plan role_name
#                 role_key = plan.role_name.lower() if plan.role_name else None

#                 if role_key in EMPLOYEE_MODEL_MAP:
#                     try:
#                         create_employee_instance(role_key, {
#                             "user": user,
#                             "contact": user.contact,
#                             "fullName": user.fullName,
#                             "email": user.email
#                         })
#                     except Exception as e:
#                         print(f"Failed to create employee record for role '{role_key}':", str(e))
#                         import traceback
#                         traceback.print_exc()
#                         raise e

#                 subscribed_plans_data.append(self._construct_plans_data(plan)[0])
#                 subscription_ids.append(subscription.id)

#             user.planPayment = plan_payment
#             user.save()

#             return Response({
#                 "message": "Plans purchased successfully.",
#                 "data": subscribed_plans_data,
#                 "subscription_ids": subscription_ids
#             }, status=status.HTTP_200_OK)

#         else:
#             plan_id = request.data.get('planId')
#             if not plan_id:
#                 return Response({"error": "Plan ID is required."}, status=status.HTTP_400_BAD_REQUEST)

#             try:
#                 plan = Plans.objects.get(id=plan_id)
#             except Plans.DoesNotExist:
#                 return Response({"error": "Invalid Plan ID."}, status=status.HTTP_404_NOT_FOUND)

#             existing_subscription = Subscription.objects.filter(user=user, status='active').first()
#             if existing_subscription:
#                 return Response({"message": "You already have an active plan."},
#                                 status=status.HTTP_208_ALREADY_REPORTED)

#             subscription = Subscription.objects.create(
#                 user=user,
#                 plan=plan,
#                 status='active',
#                 price=plan.monthlyPrice if plan.subscription_type == 'monthly' else plan.yearlyPrice
#             )

#             user.currentPlan = plan
#             user.plan.add(plan)
#             user.subscriptions.add(subscription)
#             user.planPayment = plan_payment
#             user.save()

#             plan_details = self._construct_plans_data(plan)

#             # Additional permission details
#             child_service_permissions = PlanChildServicePermission.objects.filter(plan=plan)
#             child_services = [permission.child_service.name for permission in child_service_permissions]
#             permissions_data = [
#                 {
#                     "child_service": permission.child_service.name,
#                     "can_view": permission.can_view,
#                     "can_view_globally": permission.can_view_globally,
#                     "can_create": permission.can_create,
#                     "can_edit": permission.can_edit,
#                     "can_delete": permission.can_delete,
#                 }
#                 for permission in child_service_permissions
#             ]

#             plan_data = {
#                 "plan": PlanSerializer(plan).data,
#                 "child_services": child_services,
#                 "permissions": permissions_data,
#                 "plan_details": plan_details,
#             }

#             return Response({
#                 "message": "Plan purchased successfully.",
#                 "data": plan_data,
#                 "subscription_id": subscription.id,
#             }, status=status.HTTP_200_OK)
