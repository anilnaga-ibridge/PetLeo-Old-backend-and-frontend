from django.db.models import Q
import uuid
from datetime import timedelta
from django.core.mail import send_mail
from django.utils import timezone
from django.utils.crypto import get_random_string
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from rest_framework.permissions import AllowAny, IsAuthenticated

from ServiceProvider.models import MainUser
from Veterinary.veterinarian_list.serializers import VeterinarianListSerializer
from Veterinary.models import Veterinarian
from conf import settings
from SuperAdmin.models import StaffRolesAndPermissions, StaffRoles
from Subscription.models import Subscription
from SuperAdmin.permissions import IsAuthenticatedOrSuperAdmin, IsSuperAdmin, IsSuperAdminOrActiveMainUser, IsSuperAdminOrVerifiedMainUser
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed


class AddNewVeterinarianAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        self._cleanup_expired_tokens()

        data = request.data.copy()
        service_facility_data = data.getlist('serviceFacility', [])
        # main_user_id = request.query_params.get('userId')
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            mainUserId = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)
        # Validate and parse input
        if not mainUserId:
            return Response({'error': 'User ID is required.'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            main_user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)

        email = data.get('email')
        contact = data.get('contact')
        role_id = data.get('roles_permissions')
        if not role_id:
            return Response({'error': 'Role is required.'}, status=status.HTTP_400_BAD_REQUEST)
        if Veterinarian.objects.filter(email=email).exists():
            return Response({'error': 'Email already exists.'}, status=status.HTTP_400_BAD_REQUEST)
        if Veterinarian.objects.filter(contact=contact).exists():
            return Response({'error': 'Contact number already exists.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            role = StaffRoles.objects.get(id=role_id)
        except StaffRoles.DoesNotExist:
            return Response({'error': 'Invalid Role ID.'}, status=status.HTTP_400_BAD_REQUEST)

        active_subscription = Subscription.objects.filter(user=main_user, status='active').first()
        if not active_subscription:
            return Response({'error': 'No active subscription found.'}, status=status.HTTP_403_FORBIDDEN)

        try:
            # Format service facility
            service_facility_ids = [int(x) for x in service_facility_data if str(x).isdigit()]
            data.setlist('serviceFacility', service_facility_ids)

            serializer = VeterinarianListSerializer(data=data, context={'user': main_user})
            serializer.is_valid(raise_exception=True)
            veterinarian = serializer.save()

            # Assign roles, services, subscriptions
            veterinarian.roles_permissions = role
            veterinarian.staff_role.set([role])
            permissions_qs = StaffRolesAndPermissions.objects.filter(role=role)
            services = list({p.child_service.service for p in permissions_qs})
            veterinarian.services.set(services)
            veterinarian.subscriptions.set([active_subscription])

            # Store permission snapshot
            veterinarian.permissions = self._serialize_permissions(permissions_qs)
            veterinarian.save()

            # Generate reset token
            token = get_random_string(length=32)
            veterinarian.reset_password_token = token
            veterinarian.reset_password_expiry = timezone.now() + timedelta(minutes=10)
            veterinarian.save()

            # self._send_password_reset_link(email, token, veterinarian.fullName)

            return Response({
                "message": "Veterinarian created. Password setup link sent.",
                "veterinarian": VeterinarianListSerializer(veterinarian).data,
                "plan": self._construct_plan_snapshot(role),
                "subscription_id": active_subscription.id
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    # ------------------- Helper Methods -------------------

    def _cleanup_expired_tokens(self):
        expired_qs = Veterinarian.objects.filter(reset_password_expiry__lt=timezone.now())
        count = expired_qs.count()
        expired_qs.update(reset_password_token=None, reset_password_expiry=None)
        if count > 0:
            print(f"Expired tokens cleared: {count}")

    def _send_password_reset_link(self, email, token, full_name):
        link = f"http://localhost:5173/serviceprovider/subuser/reset-password-v2/?token={token}"
        subject = "Create Your Password"
        message = f"Hello {full_name},\n\nPlease set your password using this link:\n{link}\n\nThank you."
        try:
            send_mail(subject, message, settings.EMAIL_HOST_USER, [email])
        except Exception as e:
            print(f"Failed to send email: {e}")

    def _serialize_permissions(self, qs):
        return [
            {
                "child_service": p.child_service.name,
                "can_view": p.can_view,
                "can_view_globally": p.can_view_globally,
                "can_create": p.can_create,
                "can_edit": p.can_edit,
                "can_delete": p.can_delete,
            }
            for p in qs
        ]

    def _construct_plan_snapshot(self, role):
        permissions_qs = StaffRolesAndPermissions.objects.filter(role=role).select_related('child_service__service')
        grouped = {}
        for perm in permissions_qs:
            service = perm.child_service.service.name
            if service not in grouped:
                grouped[service] = {"service": service, "permissions": []}
            grouped[service]["permissions"].append({
                "name": perm.child_service.name,
                "value": perm.child_service.value,
                "viewOnly": perm.can_view,
                "viewGlobally": perm.can_view_globally,
                "create": perm.can_create,
                "edit": perm.can_edit,
                "delete": perm.can_delete,
                "add": getattr(perm, 'can_add', False),
            })
        return {
            "plan_id": role.id,
            "main_user_role": role.main_user_role,
            "staff_service": role.staff_service,
            "role_value": role.role_value,
            "status": role.status,
            "description": role.description,
            "current": role.current,
            "services": list(grouped.values())
        }


class UpdateVeterinarianAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            mainUserId = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)
        
        id = request.query_params.get('id')
        # mainUserId = request.query_params.get('userId')
        fullName = request.data.get('fullName')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
        try:
            veterinarian = Veterinarian.objects.get(pk=id, user=user)
        except Veterinarian.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        email = request.data.get('email')
        contact = request.data.get('contact')
        if Veterinarian.objects.filter(email=email).exclude(pk=id, fullName=fullName).exists():
            return Response({'error': 'Email already in use.'}, status=status.HTTP_400_BAD_REQUEST)

        if Veterinarian.objects.filter(contact=contact).exclude(pk=id).exists():
            return Response({'error': 'Contact number already in use.'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = VeterinarianListSerializer(veterinarian, data=request.data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteVeterinarianAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        id = request.data.get('id')
        # mainUserId = request.query_params.get('userId')
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            mainUserId = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
        try:
            veterinarian = Veterinarian.objects.get(pk=id, user=user)
        except Veterinarian.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        veterinarian.delete()
        return Response({'error': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class FetchAllVeterinarianListAPIView(APIView):
    permission_classes=[IsAuthenticatedOrSuperAdmin]
    
    def post(self, request):
        # mainUserId = request.query_params.get('userId')
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            mainUserId = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)
        page_size = int(request.data.get('page_size', -1))
        page = int(request.data.get('page', 1))

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        # Validate the userId format (UUID)
        try:
            mainUserId = uuid.UUID(mainUserId)
        except ValueError:
            return Response({'error': 'Invalid User ID format. Expected a valid UUID.'},
                            status=status.HTTP_400_BAD_REQUEST)

        filters = Q()
        if mainUserId:
            filters &= Q(user_id=mainUserId)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
        veterinarians = Veterinarian.objects.filter(user=user).order_by('-createdAt')
        serializer = VeterinarianListSerializer(veterinarians, many=True, context={'user': user})

        if page_size == -1:
            response_data = serializer.data
            return Response({
                'veterinarians': response_data,
                'total_count': veterinarians.count(),
                'page': 1,
                'pages': 1
            }, status=status.HTTP_200_OK)
        # Paginate boarders
        paginator = Paginator(veterinarians, page_size)
        total_count = paginator.count
        try:
            paginated_veterinarians = paginator.page(page)
        except PageNotAnInteger:
            paginated_veterinarians = paginator.page(1)
        except EmptyPage:
            paginated_veterinarians = paginator.page(paginator.num_pages)

        paginated_veterinarians_serializer = VeterinarianListSerializer(paginated_veterinarians, many=True, context={'user': user})
        paginated_veterinarians_data = paginated_veterinarians_serializer.data

        return Response({
            'veterinarians': paginated_veterinarians_data,
            'total_count': total_count,
            'pages': paginator.num_pages,
            'page': page
        }, status=status.HTTP_200_OK)


class FetchVeterinarianByIdAPIView(APIView):
    permission_classes=[AllowAny]

    def post(self, request):
        # Expect 'id' to be provided in the request data for POST requests
        veterinarian_id = request.query_params.get('id')
        # mainUserId = request.query_params.get('userId')
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            mainUserId = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        if veterinarian_id is None:
            return Response({'error': 'ID not provided.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            veterinarian = Veterinarian.objects.get(pk=veterinarian_id, user=user)
        except Veterinarian.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = VeterinarianListSerializer(veterinarian, context={'user': user})
        return Response(serializer.data, status=status.HTTP_200_OK)


class SwitchVeterinarianStatusesAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        id = request.data.get('id')
        veterinarianStatus = request.data.get('status')
        blocked = request.data.get('blocked')
        # mainUserId = request.query_params.get('userId')
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            mainUserId = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            veterinarian = Veterinarian.objects.get(pk=id, user=user)
        except Veterinarian.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = VeterinarianListSerializer(veterinarian, data=request.data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

