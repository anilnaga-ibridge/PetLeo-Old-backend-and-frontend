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

from SuperAdmin.models import StaffRoles, StaffRolesAndPermissions
from Subscription.models import Subscription
from Settings.models import BookingConfiguration 
from ServiceProvider.models import MainUser
from .serializers import PetSitterSerializer
from PetSitterList.models import PetSitter



# Add/create new PetSitter
class AddNewPetSitterAPIView(APIView):
    permission_classes=[AllowAny]
    
    def delete_expired_tokens(self):
        expired_tokens = PetSitter.objects.filter(reset_password_expiry__lt=timezone.now())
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
        contact_number = request.data.get('contact')
        mainUserId = request.query_params.get('userId')
        role_id = request.data.get('roles_permissions')
        
        if not role_id:
            return Response({'error': 'Role is required.'}, status=status.HTTP_400_BAD_REQUEST)

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        if PetSitter.objects.filter(email=email).exists():
            return Response(
                {"error": "PetSitter email already exists."},
                status=status.HTTP_400_BAD_REQUEST
            )
        if PetSitter.objects.filter(contact=contact_number).exists():
            return Response(
                {"error": "PetSitter contact number already exists."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Check if boarder exists based on email
        try:
            role = StaffRoles.objects.get(id=role_id)
        except StaffRoles.DoesNotExist:
            return Response({'error': 'Invalid Role ID.'}, status=status.HTTP_400_BAD_REQUEST)

        active_subscription = Subscription.objects.filter(user=user, status='active').first()
        if not active_subscription:
            return Response({'error': 'No active subscription found.'}, status=status.HTTP_400_BAD_REQUEST)
        
        petSitter = PetSitter.objects.filter(email=email, user=user).first()
        if petSitter:
            if not petSitter.is_password_created:
                token = get_random_string(length=32)
                petSitter.reset_password_token = token
                petSitter.reset_password_expiry = timezone.now() + timedelta(hours=1)
                petSitter.save()
                # self.send_password_reset_link(email, token, petSitter.fullName)

                response_data = PetSitterSerializer(petSitter).data
                return Response({
                    'message': 'A link to create your password has been sent to your email.',
                    'userData': response_data,
                    'userAbilities': [{"action": "manage", "subject": "all"}]
                }, status=status.HTTP_200_OK)
            else:
                return Response({
                    'message': 'User with this email is already verified.'
                }, status=status.HTTP_400_BAD_REQUEST)

        # If Pet sitter doesn't exist, create a new one
        serializer = PetSitterSerializer(data=request.data, context={'user': user})

        if serializer.is_valid():
            petSitter = serializer.save()
            
            petSitter.roles_permissions = role
            petSitter.staff_role.set([role])
            permissions_qs = StaffRolesAndPermissions.objects.filter(role=role)
            services = list({p.child_service.service for p in permissions_qs})
            petSitter.services.set(services)
            petSitter.subscriptions.set([active_subscription])
            petSitter.permissions = self._serialize_permissions(permissions_qs)
            
            token = get_random_string(length=32)
            petSitter.reset_password_token = token
            petSitter.reset_password_expiry = timezone.now() + timedelta(hours=1)
            petSitter.save()
            # self.send_password_reset_link(email, token, petSitter.fullName)

            response_data = PetSitterSerializer(petSitter).data
            return Response({
                'userData': response_data,
                "message": "Veterinarian created. Password setup link sent.",
                "petsitter": response_data,
                "plan": self._construct_plan_snapshot(role),
                "subscription_id": active_subscription.id}, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdatePetSitterAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        id = request.query_params.get('id')
        mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
        try:
            petSitter = PetSitter.objects.get(pk=id, user=user)
        except PetSitter.DoesNotExist:
            return Response({'error': 'Pet Sitter Not found.'}, status=status.HTTP_404_NOT_FOUND)

        email = request.data.get('email')
        contact = request.data.get('contact')
        if PetSitter.objects.filter(email=email).exclude(pk=id).exists():
            return Response({'error': 'Email already in use.'}, status=status.HTTP_400_BAD_REQUEST)

        if PetSitter.objects.filter(contact=contact).exclude(pk=id).exists():
            return Response({'error': 'Contact number already in use.'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = PetSitterSerializer(petSitter, data=request.data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeletePetSitterAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        id = request.data.get('id')
        mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
        try:
            petSitter = PetSitter.objects.get(pk=id, user=user)
        except PetSitter.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        petSitter.delete()
        return Response({'error': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class FetchAllPetSitterListAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        page_size = int(request.data.get('page_size', -1))
        page = int(request.data.get('page', 1))
        mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        filters = Q()
        if mainUserId:
            filters &= Q(user_id=mainUserId)

        petSitters = PetSitter.objects.filter(user=user).order_by('-createdAt')
        serializer = PetSitterSerializer(petSitters, many=True, context={'user': user})
        response_data = serializer.data

        if page_size == -1:
            return Response({
                'petSitters': response_data,
                'total_count': petSitters.count(),
                'page': 1,
                'pages': 1
            })
        paginator = Paginator(petSitters, page_size)
        total_count = paginator.count
        try:
            paginated_petSitters = paginator.page(page)
        except PageNotAnInteger:
            paginated_petSitters = paginator.page(1)
        except EmptyPage:
            paginated_petSitters = paginator.page(paginator.num_pages)

        paginated_petSitters_serializer = PetSitterSerializer(paginated_petSitters, many=True, context={'user': user})
        paginated_petSitters_data = paginated_petSitters_serializer.data

        return Response({
            'petSitters': paginated_petSitters_data,
            'total_count': total_count,
            'page': page,
            'page_size': paginator.num_pages
        }, status=status.HTTP_200_OK)


class FetchPetSitterByIdAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        # Expect 'id' to be provided in the request data for POST requests
        petSitter_id = request.query_params.get('id')
        mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        if petSitter_id is None:
            return Response({'error': 'ID not provided.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            petSitter = PetSitter.objects.get(pk=petSitter_id)
        except PetSitter.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = PetSitterSerializer(petSitter, context={'user': user})
        return Response(serializer.data, status=status.HTTP_200_OK)


class SwitchPetSitterStatusesAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        id = request.data.get('id')
        petSitterStatus = request.data.get('status')
        blocked = request.data.get('blocked')
        mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            petSitter = PetSitter.objects.get(pk=id, user=user)
        except PetSitter.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = PetSitterSerializer(petSitter, data=request.data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)