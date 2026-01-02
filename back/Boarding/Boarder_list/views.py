from datetime import timedelta
from django.core.mail import send_mail
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q
from django.utils import timezone
from django.utils.crypto import get_random_string
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

from ServiceProvider.models import MainUser
from Settings.models import BookingConfiguration
from .serializers import BoarderListSerializer
from Boarding.models import Boarder
from SuperAdmin.models import StaffRoles, StaffRolesAndPermissions
from Subscription.models import Subscription
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed


class AddNewBoarderAPIView(APIView):
    permission_classes=[AllowAny]
    
    def delete_expired_tokens(self):
        expired_tokens = Boarder.objects.filter(reset_password_expiry__lt=timezone.now())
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
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            main_user_id = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)
        # main_user_id = request.query_params.get('userId')
        email = request.data.get('email')
        contact_number = request.data.get('contact')
        role_id = request.data.get('roles_permissions')

        if not role_id:
            return Response({'error': 'Role is required.'}, status=status.HTTP_400_BAD_REQUEST)

        if Boarder.objects.filter(contact=contact_number).exists():
            return Response({"error": "Boarder contact number already exists."}, status=status.HTTP_400_BAD_REQUEST)

        if Boarder.objects.filter(email=email).exists():
            return Response({"error": "Boarder email already exists."}, status=status.HTTP_400_BAD_REQUEST)

        if not main_user_id:
            return Response({'error': 'User ID and role is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=main_user_id)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            role = StaffRoles.objects.get(id=role_id)
        except StaffRoles.DoesNotExist:
            return Response({'error': 'Invalid Role ID.'}, status=status.HTTP_400_BAD_REQUEST)

        active_subscription = Subscription.objects.filter(user=user, status='active').first()
        if not active_subscription:
            return Response({'error': 'No active subscription found.'}, status=status.HTTP_400_BAD_REQUEST)

        booking_config = BookingConfiguration.objects.filter(user=user).order_by('-createdAt').first()
        if not booking_config:
            return Response({'error': 'No BookingConfiguration found for the user.'}, status=status.HTTP_404_NOT_FOUND)

        # oneDayPriceId = booking_config.id

        boarder = Boarder.objects.filter(email=email, user=user).first()
        if boarder:
            if not boarder.is_password_created:
                token = get_random_string(length=32)
                boarder.reset_password_token = token
                boarder.reset_password_expiry = timezone.now() + timedelta(hours=1)
                boarder.save()
                # self.send_password_reset_link(email, token, boarder.fullName)

                response_data = BoarderListSerializer(boarder).data
                return Response({
                    'message': 'A link to create your password has been sent to your email.',
                    'userData': response_data,
                    'userAbilities': [{"action": "manage", "subject": "all"}]
                }, status=status.HTTP_200_OK)
            else:
                return Response({
                    'message': 'User with this email is already verified.'
                }, status=status.HTTP_400_BAD_REQUEST)

        serializer = BoarderListSerializer(data=request.data, context={'user': user})
        if serializer.is_valid():
            boarder = serializer.save()
            boarder.roles_permissions = role
            boarder.staff_role.set([role])

            permissions_qs = StaffRolesAndPermissions.objects.filter(role=role)
            services = list({p.child_service.service for p in permissions_qs})
            boarder.services.set(services)

            boarder.subscriptions.set([active_subscription])
            boarder.permissions = self._serialize_permissions(permissions_qs)

            boarder.oneDayPrice = booking_config
            token = get_random_string(length=32)
            boarder.reset_password_token = token
            boarder.reset_password_expiry = timezone.now() + timedelta(hours=1)
            boarder.user_role = 'subuser'
            boarder.save()

            return Response({
                'boarder': BoarderListSerializer(boarder).data,
                "plan": self._construct_plan_snapshot(role),
                "subscription_id": active_subscription.id
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateBoarderAPIView(APIView):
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
        id = request.query_params.get('boarderId')
        # mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            boarder = Boarder.objects.get(pk=id, user=user)
        except Boarder.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        email = request.data.get('email')
        contact = request.data.get('contact')

        if Boarder.objects.filter(email=email).exclude(pk=id).exists():
            return Response({'error': 'Email already in use.'}, status=status.HTTP_400_BAD_REQUEST)

        if Boarder.objects.filter(contact=contact).exclude(pk=id).exists():
            return Response({'error': 'Contact number already in use.'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = BoarderListSerializer(boarder, data=request.data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteBoarderAPIView(APIView):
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
        # mainUserId = request.query_params.get('userId')
        id = request.data.get('boarderId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotexist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            boarder = Boarder.objects.get(pk=id, user=user)
        except Boarder.DoesNotExist:
            return Response({'error': 'Boarder Not found.'}, status=status.HTTP_404_NOT_FOUND)

        boarder.delete()
        return Response({'message': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class FetchAllBoarderListAPIView(APIView):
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
        # mainUserId = request.query_params.get('userId')
        page_size = int(request.data.get('page_size', -1))
        page = int(request.data.get('page', 1))

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        # Applying filters
        filters = Q()
        if mainUserId:
            filters &= Q(user_id=mainUserId)
        # if status_filter:
        #     filters &= Q(status=status_filter)

        # Fetching boarders based on filters
        boarders = Boarder.objects.filter(user=user).order_by('-createdAt')
        boardersSerializer = BoarderListSerializer(boarders, many=True, context={'user': user})

        # If page_size is -1, return all data
        if page_size == -1:
            boarders_data = boardersSerializer.data
            # Fetch and add related 'oneDayPrice' details
            for boarder in boarders_data:
                one_day_price_id = boarder.get('oneDayPrice')
                if one_day_price_id:
                    try:
                        one_day_price = BookingConfiguration.objects.get(id=one_day_price_id)
                        boarder['oneDayPriceDetails'] = {
                            'petDaycareAmountPerDay': one_day_price.petDaycareAmountPerDay,
                            'petBoardingAmountPerDay': one_day_price.petBoardingAmountPerDay,
                            'id': one_day_price.id,
                            'createdAt': one_day_price.createdAt,
                            'updatedAt': one_day_price.updatedAt,
                        }
                    except BookingConfiguration.DoesNotExist:
                        boarder['oneDayPriceDetails'] = None  # No price found for this ID
                else:
                    boarder['oneDayPriceDetails'] = None  # No price ID available

            return Response({
                'boarderList': boarders_data,
                'total_count': boarders.count(),
                'page': 1,
                'pages': 1
            }, status=status.HTTP_200_OK)
        # Paginate boarders
        paginator = Paginator(boarders, page_size)
        total_count = paginator.count
        try:
            paginated_boarders = paginator.page(page)
        except PageNotAnInteger:
            paginated_boarders = paginator.page(1)
        except EmptyPage:
            paginated_boarders = paginator.page(paginator.num_pages)

        paginated_boarders_serializer = BoarderListSerializer(paginated_boarders, many=True, context={'user': user})
        paginated_boarders_data = paginated_boarders_serializer.data
        for boarder in paginated_boarders_data:
            one_day_price_id = boarder.get('oneDayPrice')
            if one_day_price_id:
                try:
                    one_day_price = BookingConfiguration.objects.get(id=one_day_price_id)
                    boarder['oneDayPriceDetails'] = {
                        'petBoardingAmountPerDay': one_day_price.petBoardingAmountPerDay,
                        'petDaycareAmountPerDay': one_day_price.petDaycareAmountPerDay,
                        'id': one_day_price.id,
                        'createdAt': one_day_price.createdAt,
                        'updatedAt': one_day_price.updatedAt,
                    }
                except BookingConfiguration.DoesNotExist:
                    boarder['oneDayPriceDetails'] = None  # No price found for this ID
            else:
                boarder['oneDayPriceDetails'] = None  # No price ID available
        return Response({
            # 'oneDayPriceDetails': onedaypriceSerializer.data,
            'boarderList': paginated_boarders_data,
            'total_count': total_count,
            'page': page,
            'pages': paginator.num_pages
        }, status=status.HTTP_200_OK)


class FetchBoarderByIdAPIView(APIView):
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
        # Expect 'id' to be provided in the request data for POST requests
        boarder_id = request.query_params.get('boarderId')
        # mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotexist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        if boarder_id is None:
            return Response({'error': 'ID not provided.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            boarder = Boarder.objects.get(pk=boarder_id, user=user)
        except Boarder.DoesNotExist:
            return Response({'error': 'Boarder Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = BoarderListSerializer(boarder, context={'user': user})
        return Response(serializer.data, status=status.HTTP_200_OK)


class SwitchBoarderStatusesAPIView(APIView):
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
        
        id = request.data.get('boarderId')
        # mainUserId = request.query_params.get('userId')
        boarderStatus = request.data.get('status')
        blocked = request.data.get('blocked')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotexist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            boarder = Boarder.objects.get(pk=id, user=user)
        except Boarder.DoesNotExist:
            return Response({'error': 'Boarder Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = BoarderListSerializer(boarder, data=request.data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


#1
# class AddNewBoarderAPIView(APIView):
#     def delete_expired_tokens(self):
#         expired_tokens = Boarder.objects.filter(reset_password_expiry__lt=timezone.now())
#         expired_count = expired_tokens.count()
#         expired_tokens.update(reset_password_token=None, reset_password_expiry=None)
#         if expired_count > 0:
#             print(f"Deleted {expired_count} expired tokens")

#     def generate_user_token(self, user):
#         refresh = RefreshToken.for_user(user)
#         access_token = str(refresh.access_token)
#         bearer_token = f"Bearer {access_token}"
#         user.token = bearer_token
#         user.save()
#         return bearer_token

#     def send_password_reset_link(self, email, token, fullname):
#         password_reset_url = f"http://localhost:5173/serviceprovider/subuser/reset-password-v2/?token={token}"
#         subject = "Create Your Password"
#         message = f'Hello {fullname},\n\nPlease create your password using the link below:\n\n{password_reset_url}\n\nThank you!'
#         from_email = 'noreply@example.com'
#         recipient_list = [email]

#         send_mail(subject, message, from_email, recipient_list, fail_silently=False)

#     def post(self, request):
#         mainUserId = request.query_params.get('userId')
#         email = request.data.get('email')
#         contact_number = request.data.get('contact')
#         user_role = request.data.get('user_role')
        
#         if not mainUserId and not user_role:
#             return Response({'error': 'User ID and role is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             user = MainUser.objects.get(id=mainUserId)
#         except MainUser.DoesNotExist:
#             return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

#         # Check for existing boarder by email or contact number
#         if Boarder.objects.filter(contact=contact_number).exists():
#             return Response({"error": "Boarder contact number already exists."}, status=status.HTTP_400_BAD_REQUEST)

#         if Boarder.objects.filter(email=email).exists():
#             return Response({"error": "Boarder email already exists."}, status=status.HTTP_400_BAD_REQUEST)

#         booking_config = BookingConfiguration.objects.filter(user=user).order_by('-createdAt').first()
#         if not booking_config:
#             return Response({'error': 'No BookingConfiguration found for the user.'}, status=status.HTTP_404_NOT_FOUND)

#         oneDayPriceId = booking_config.id

#         # Check if boarder exists based on email
#         boarder = Boarder.objects.filter(email=email, user=user).first()

#         if boarder:
#             if not boarder.is_password_created:
#                 token = self.generate_user_token(length=32)
#                 boarder.reset_password_token = token
#                 boarder.reset_password_expiry = timezone.now() + timedelta(hours=1)
#                 boarder.save()
#                 self.send_password_reset_link(email, token, boarder.fullName)

#                 response_data = BoarderListSerializer(boarder).data
#                 # response_data['oneDayPrice'] = onedaypriceId
#                 return Response({
#                     'message': 'A link to create your password has been sent to your email.',
#                     'userData': response_data,
#                     # 'bookingConfiguration': onedaypriceSerializer.data,
#                     'userAbilities': [{"action": "manage", "subject": "all"}]
#                 }, status=status.HTTP_200_OK)
#             else:
#                 return Response({
#                     'message': 'User with this email is already verified.'
#                 }, status=status.HTTP_400_BAD_REQUEST)

#         serializer = BoarderListSerializer(data=request.data, context={'user': user})

#         if serializer.is_valid():
#             boarder = serializer.save()
#             boarder.oneDayPrice = booking_config
#             # Set up token for password reset
#             token = get_random_string(length=32)
#             boarder.reset_password_token = token
#             boarder.reset_password_expiry = timezone.now() + timedelta(hours=1)
#             boarder.save()

#             response_data = BoarderListSerializer(boarder).data
#             return Response({'userData': response_data,
#                              # 'bookingConfiguration': booking_config_data,
#                              },
#                             status=status.HTTP_201_CREATED)

#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# class FetchAllBoarderListAPIView(APIView):
#     def post(self, request):
#         serviceProviderId = request.query_params.get('user_id')
#         print('serviceProvider', serviceProviderId)
#
#         boarders = Boarder.objects.all().order_by('-createdAt')
#         onedayprice = BookingConfiguration.objects.all().order_by('-createdAt')
#         onedaypriceSerializer = BookingConfigurationSerializer(onedayprice, many=True)
#         boardersSerializer = BoarderListSerializer(boarders, many=True)
#         # all_data = (onedaypriceSerializer.data + boardersSerializer.data)
#         return Response({'oneDayPriceDetails': onedaypriceSerializer.data,'boarderList': boardersSerializer.data}, status=status.HTTP_200_OK)






