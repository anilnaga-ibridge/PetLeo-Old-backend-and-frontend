from datetime import timedelta
from django.core.mail import send_mail
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q
from django.utils import timezone
from django.utils.crypto import get_random_string
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import AllowAny, IsAuthenticated

from ServiceProvider.models import MainUser
from Walking.walker.serializers import WalkerSerializer
from Walking.models import Walker
from SuperAdmin.models import StaffRoles, StaffRolesAndPermissions
from Subscription.models import Subscription
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed


# Add/create new Walker
class AddNewWalkerAPIView(APIView):
    permission_classes=[AllowAny]
    
    def delete_expired_tokens(self):
        expired_tokens = Walker.objects.filter(reset_password_expiry__lt=timezone.now())
        expired_count = expired_tokens.count()
        expired_tokens.update(reset_password_token=None, reset_password_expiry=None)
        if expired_count > 0:
            print(f"Deleted {expired_count} expired tokens")

    def generate_user_token(self, user):
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        bearer_token = f"Bearer {access_token}"
        user.token = bearer_token
        user.save()
        return bearer_token

    def send_password_reset_link(self, email, token, fullname):
        password_reset_url = f"http://localhost:5173/serviceprovider/subuser/reset-password-v2/?token={token}"
        subject = "Create Your Password"
        message = f'Hello {fullname},\n\nPlease create your password using the link below:\n\n{password_reset_url}\n\nThank you!'
        from_email = 'noreply@example.com'
        recipient_list = [email]

        send_mail(subject, message, from_email, recipient_list, fail_silently=False)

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

    def post(self, request):
        email = request.data.get('email')
        contact = request.data.get('contact')
        # mainUserId = request.query_params.get('userId')
        role_id = request.data.get('roles_permissions')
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
        
        if not role_id:
            return Response({'error': 'Role is required.'}, status=status.HTTP_400_BAD_REQUEST)
        if Walker.objects.filter(email=email).exists():
            return Response({'error': 'Email already exists.'}, status=status.HTTP_400_BAD_REQUEST)
        if Walker.objects.filter(contact=contact).exists():
            return Response({'error': 'Contact number already exists.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            role = StaffRoles.objects.get(id=role_id)
        except StaffRoles.DoesNotExist:
            return Response({'error': 'Invalid Role ID.'}, status=status.HTTP_400_BAD_REQUEST)

        active_subscription = Subscription.objects.filter(user=user, status='active').first()
        if not active_subscription:
            return Response({'error': 'No active subscription found.'}, status=status.HTTP_403_FORBIDDEN)
        
        if Walker.objects.filter(email=email).exists():
            return Response(
                {"error": "Walker email already exists."},
                status=status.HTTP_400_BAD_REQUEST
            )
        if Walker.objects.filter(contact=contact).exists():
            return Response(
                {"error": "Walker contact number already exists."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Check if boarder exists based on email
        walker = Walker.objects.filter(email=email, user=user).first()
        # if walker:
        #     if not walker.is_password_created:
        #         token = get_random_string(length=32)
        #         walker.reset_password_token = token
        #         walker.reset_password_expiry = timezone.now() + timedelta(hours=1)
        #         walker.save()
        #         # self.send_password_reset_link(email, token, walker.fullName)

        #         response_data = WalkerSerializer(walker).data
        #         return Response({
        #             'message': 'A link to create your password has been sent to your email.',
        #             'userData': response_data,
        #             'userAbilities': [{"action": "manage", "subject": "all"}]
        #         }, status=status.HTTP_200_OK)
        #     else:
        #         return Response({
        #             'message': 'User with this email is already verified.'
        #         }, status=status.HTTP_400_BAD_REQUEST)

        # If boarder doesn't exist, create a new one
        serializer = WalkerSerializer(data=request.data, context={'user': user})

        if serializer.is_valid():
            walker = serializer.save()
            token = get_random_string(length=32)
            walker.reset_password_token = token
            walker.reset_password_expiry = timezone.now() + timedelta(hours=1)
            walker.save()
            
             # Assign roles, services, subscriptions
            walker.roles_permissions = role
            walker.staff_role.set([role])
            permissions_qs = StaffRolesAndPermissions.objects.filter(role=role)
            services = list({p.child_service.service for p in permissions_qs})
            walker.services.set(services)
            walker.subscriptions.set([active_subscription])

            # Store permission snapshot
            walker.permissions = self._serialize_permissions(permissions_qs)
            walker.save()
            # self.send_password_reset_link(email, token, walker.fullName)

            response_data = WalkerSerializer(walker).data
            return Response({
                'userData': response_data,
                "message": "Veterinarian created. Password setup link sent.",
                "walker": response_data,
                "plan": self._construct_plan_snapshot(role),
                "subscription_id": active_subscription.id}, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateWalkerAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        id = request.query_params.get('id')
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
            walker = Walker.objects.get(pk=id, user=user)
        except Walker.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        email = request.data.get('email')
        contact = request.data.get('contact')
        if Walker.objects.filter(email=email).exclude(pk=id).exists():
            return Response({'error': 'Email already in use.'}, status=status.HTTP_400_BAD_REQUEST)

        if Walker.objects.filter(contact=contact).exclude(pk=id).exists():
            return Response({'error': 'Contact number already in use.'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = WalkerSerializer(walker, data=request.data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteWalkerAPIView(APIView):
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
            walker = Walker.objects.get(pk=id, user=user)
        except Walker.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        walker.delete()
        return Response({'error': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class FetchAllWalkerListAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        page_size = int(request.data.get('page_size', -1))
        page = int(request.data.get('page', 1))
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
        filters = Q()
        if mainUserId:
            filters &= Q(user_id=mainUserId)

        walkers = Walker.objects.filter(user=user).order_by('-createdAt')
        serializer = WalkerSerializer(walkers, many=True)

        if page_size == -1:
            return Response({
                'walkers': serializer.data,
                'total_count': walkers.count(),
                'page': 1,
                'page_size': 1,
            })
        paginator = Paginator(walkers, page_size)
        total_count = paginator.count
        try:
            paginated_walkers = paginator.page(page)
        except PageNotAnInteger:
            paginated_walkers = paginator.page(1)
        except EmptyPage:
            paginated_walkers = paginator.page(paginator.num_pages)

        paginated_walkers_serializer = WalkerSerializer(paginated_walkers, many=True, context={'user': user})
        paginated_walkers_data = paginated_walkers_serializer.data

        return Response({
            'walkers': paginated_walkers_data,
            'total_count': total_count,
            'page': page,
            'page_size': paginator.num_pages
        }, status=status.HTTP_200_OK)


class FetchWalkerByIdAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        # Expect 'id' to be provided in the request data for POST requests
        walker_id = request.query_params.get('id')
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

        if walker_id is None:
            return Response({'error': 'ID not provided.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            walker = Walker.objects.get(pk=walker_id, user=user)
        except Walker.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = WalkerSerializer(walker, context={'user': user})
        return Response(serializer.data, status=status.HTTP_200_OK)


class SwitchWalkerStatusesAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        id = request.data.get('id')
        boarderStatus = request.data.get('status')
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
            walker = Walker.objects.get(pk=id, user=user)
        except Walker.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = WalkerSerializer(walker, data=request.data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)