from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import ServiceProviderSerializer
from ..utils import get_plan_and_permissions, get_staff_role_and_permissions
from ServiceProvider.newLogin.serializers import EMPLOYEE_MODELS
from django.contrib.auth import authenticate
from django.core.exceptions import MultipleObjectsReturned
# from ServiceProvider.auth_utils.token_utils import TokenGenerator  # Our custom token utility
from datetime import datetime, timedelta

from Boarding.Boarder_list.serializers import BoarderListSerializer
from Daycare.dayCareTaker.serializers import DaycareTakerSerializer
from Grooming.Groomer_list.serializers import GroomerListSerializer
from PetSitterList.serializers import PetSitterSerializer
from PetStoreList.serializers import PetStoreSerializer
from Training.Trainer_list.serializers import TrainerListSerializer
from Veterinary.veterinarian_list.serializers import VeterinarianListSerializer
from Walking.walker.serializers import WalkerSerializer
from ServiceProvider.auth_utils.helpers import generate_jwt_token

# from conf.authentication import generate_jwt_token

EMPLOYEE_SERIALIZERS = [
    ServiceProviderSerializer,
    BoarderListSerializer,
    DaycareTakerSerializer,
    GroomerListSerializer,
    PetSitterSerializer,
    PetStoreSerializer,
    TrainerListSerializer,
    VeterinarianListSerializer,
    WalkerSerializer
]


class VerifyServiceProviderAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, format=None):
        otp = request.data.get('otp')
        contact = request.data.get('contact')
        email = request.data.get('email', None)

        if not otp or not contact:
            return Response(
                {'error': 'OTP and phone number are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Search in all employee models
        user = None
        matched_index = None
        for index, model in enumerate(EMPLOYEE_MODELS):
            try:
                user = model.objects.filter(contact=contact, otp=otp).latest('createdAt')
                matched_index = index
                break
            except model.DoesNotExist:
                continue
            except MultipleObjectsReturned:
                user = model.objects.filter(contact=contact, otp=otp).latest('createdAt')
                matched_index = index
                break

        # Fallback: authenticate
        if not user:
            user = authenticate(request, contact=contact, otp=otp)
            if not user:
                return Response(
                    {'error': 'Invalid OTP or phone number'},
                    status=status.HTTP_400_BAD_REQUEST
                )

        # Step-based verification logic
        if hasattr(user, 'current_step'):
            if user.current_step == 0:
                user.is_verified = True
                user.is_active = True
            elif user.current_step == 1:
                user.is_email_verified = True
                user.is_logged_in = True
                user.activity_status = 'active'
                if email:
                    user.email = email

                if all([
                    getattr(user, 'is_email_verified', False),
                    getattr(user, 'is_businessOverview_verified', False),
                    getattr(user, 'is_businessDetails_verified', False),
                    getattr(user, 'is_documents_verified', False),
                ]):
                    user.is_allFields_verified = True

        # Clear OTP fields
        user.otp = None
        user.otp_expiry = None
        user.is_logged_in = True
        user.save()

        # Generate auth custom token
        access_token = generate_jwt_token(user)

        # Serialize user
        if matched_index is not None and matched_index < len(EMPLOYEE_SERIALIZERS):
            serializer_class = EMPLOYEE_SERIALIZERS[matched_index]
            serializer = serializer_class(user).data
        else:
            return Response({'error': 'Serializer not found for the user type.'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        # Get plan data
        if getattr(user, 'user_role', '') in ['company', 'individual']:
            plan_data = get_plan_and_permissions(user.currentPlan) if user.currentPlan else None
        else:
            if getattr(user, 'roles_permissions', None):
                plan_data = get_staff_role_and_permissions(user.roles_permissions)
            else:
                plan_data = {}

        return Response({
            'message': 'User verified successfully',
            'userData': serializer,
            'accessToken': access_token,
            # 'refreshToken': refresh_token,
            'userAbilities': [{"action": "manage", "subject": "all"}],
            'plan_data': plan_data,
            'user_role': serializer.get('user_role')
        }, status=status.HTTP_200_OK)
        
        

# worked but the response is not accurate
# class VerifyServiceProviderAPIView(APIView):
#     permission_classes = [AllowAny]

#     def post(self, request, format=None):
#         # Extract data from request
#         otp = request.data.get('otp')
#         contact = request.data.get('contact')
#         email = request.data.get('email', None)

#         # Validate required fields
#         if not otp or not contact:
#             return Response(
#                 {'error': 'OTP and phone number are required'},
#                 status=status.HTTP_400_BAD_REQUEST
#             )

#         # Try to find user across all employee models
#         user = None
#         matched_index = None
        
#         for index, model in enumerate(EMPLOYEE_MODELS):
#             try:
#                 # Get the most recent user matching contact and OTP
#                 user = model.objects.filter(contact=contact, otp=otp).latest('createdAt')
#                 matched_index = index
#                 break
#             except model.DoesNotExist:
#                 continue
#             except MultipleObjectsReturned:
#                 # Handle case where multiple users exist
#                 user = model.objects.filter(contact=contact, otp=otp).latest('createdAt')
#                 matched_index = index
#                 break

#         # Fallback to authentication backend
#         if not user:
#             user = authenticate(request, contact=contact, otp=otp)
#             if not user:
#                 return Response(
#                     {'error': 'Invalid OTP or phone number'},
#                     status=status.HTTP_400_BAD_REQUEST
#                 )

#         # Step-based verification
#         self._handle_step_verification(user, email)

#         # Clear OTP after verification
#         user.otp = None
#         user.otp_expiry = None
#         user.save()

#         # Generate encrypted tokens
#         token_generator = TokenGenerator()
#         serializer = self._get_user_serializer(user, matched_index)
        
#         if isinstance(serializer, Response):
#             return serializer

#         # Prepare user data for token
#         user_data = {
#             'id': str(user.id),
#             'user_role': getattr(user, 'user_role', ''),
#             'contact': user.contact,
#             'email': user.email if hasattr(user, 'email') else None,
#             'is_verified': user.is_verified,
#             'current_step': getattr(user, 'current_step', 0)
#         }

#         # Generate tokens
#         token_data = {
#             'access': token_generator.create_access_token(user_data),
#             'refresh': token_generator.create_refresh_token(str(user.id)),
#             'auth_token': user.generate_auth_token()
#         }

#         # Get plan data based on user role
#         plan_data = self._get_plan_data(user)

#         return Response({
#             'message': 'User verified successfully',
#             'userData': serializer.data,
#             'tokens': {
#                 'access': token_data['access'],
#                 'refresh': token_data['refresh'],
#                 'auth': token_data['auth_token'],
#                 'expires_in': token_generator.ACCESS_TOKEN_EXPIRE_MINUTES * 60  # in seconds
#             },
#             'userAbilities': [{"action": "manage", "subject": "all"}],
#             'plan_data': plan_data,
#             'user_role': getattr(user, 'user_role', 'serviceProvider')
#         }, status=status.HTTP_200_OK)

#     def _handle_step_verification(self, user, email):
#         """Handle step-based verification logic"""
#         if hasattr(user, 'current_step'):
#             if user.current_step == 0:
#                 user.is_verified = True
#                 user.is_active = True
#             elif user.current_step == 1:
#                 user.is_email_verified = True
#                 user.is_logged_in = True
#                 user.activity_status = 'active'
#                 if email:
#                     user.email = email

#                 # Check if all verifications are complete
#                 if all([
#                     getattr(user, 'is_email_verified', False),
#                     getattr(user, 'is_businessOverview_verified', False),
#                     getattr(user, 'is_businessDetails_verified', False),
#                     getattr(user, 'is_documents_verified', False)
#                 ]):
#                     user.is_allFields_verified = True
#             user.save()

#     def _get_user_serializer(self, user, matched_index):
#         """Get the appropriate serializer for the user"""
#         if matched_index is not None and matched_index < len(EMPLOYEE_SERIALIZERS):
#             serializer_class = EMPLOYEE_SERIALIZERS[matched_index]
#             return serializer_class(user)
#         return Response(
#             {'error': 'Serializer not found for the user type.'},
#             status=status.HTTP_500_INTERNAL_SERVER_ERROR
#         )

#     def _get_plan_data(self, user):
#         """Get plan or permission data based on user role"""
#         if getattr(user, 'user_role', '') in ['company', 'individual']:
#             return get_plan_and_permissions(user.currentPlan) if user.currentPlan else None
#         else:
#             if getattr(user, 'roles_permissions', None):
#                 return get_staff_role_and_permissions(user.roles_permissions)
#             return {}

# worked with token
# class VerifyServiceProviderAPIView(APIView):
#     permission_classes = [AllowAny]

#     def post(self, request, format=None):
#         # Extract data from request
#         otp = request.data.get('otp')
#         contact = request.data.get('contact')
#         email = request.data.get('email', None)

#         # Validate required fields
#         if not otp or not contact:
#             return Response(
#                 {'error': 'OTP and phone number are required'},
#                 status=status.HTTP_400_BAD_REQUEST
#             )

#         # Try to find user across all employee models
#         user = None
#         matched_index = None
        
#         for index, model in enumerate(EMPLOYEE_MODELS):
#             try:
#                 # Get the most recent user matching contact and OTP
#                 user = model.objects.filter(contact=contact, otp=otp).latest('createdAt')
#                 matched_index = index
#                 break
#             except model.DoesNotExist:
#                 continue
#             except MultipleObjectsReturned:
#                 # Handle case where multiple users exist (shouldn't happen with proper constraints)
#                 user = model.objects.filter(contact=contact, otp=otp).latest('createdAt')
#                 matched_index = index
#                 break

#         # Fallback to authentication backend
#         if not user:
#             user = authenticate(request, contact=contact, otp=otp)
#             if not user:
#                 return Response(
#                     {'error': 'Invalid OTP or phone number'},
#                     status=status.HTTP_400_BAD_REQUEST
#                 )

#         # Step-based verification
#         self._handle_step_verification(user, email)

#         # Clear OTP after verification
#         user.otp = None
#         user.otp_expiry = None
#         user.save()

#         # Generate tokens
#         token_data = self._generate_tokens(user)
        
#         # Get user serializer
#         serializer = self._get_user_serializer(user, matched_index)
#         if isinstance(serializer, Response):
#             return serializer

#         # Get plan data based on user role
#         plan_data = self._get_plan_data(user)

#         return Response({
#             'message': 'User verified successfully',
#             'userData': serializer.data,
#             'accessToken': token_data['access'],
#             'refreshToken': token_data['refresh'],
#             'authToken': token_data['auth_token'],
#             'userAbilities': [{"action": "manage", "subject": "all"}],
#             'plan_data': plan_data,
#             'user_role': getattr(user, 'user_role', 'serviceProvider')
#         }, status=status.HTTP_200_OK)

#     def _handle_step_verification(self, user, email):
#         """Handle step-based verification logic"""
#         if hasattr(user, 'current_step'):
#             if user.current_step == 0:
#                 user.is_verified = True
#                 user.is_active = True
#             elif user.current_step == 1:
#                 user.is_email_verified = True
#                 user.is_logged_in = True
#                 user.activity_status = 'active'
#                 if email:
#                     user.email = email

#                 # Check if all verifications are complete
#                 if all([
#                     getattr(user, 'is_email_verified', False),
#                     getattr(user, 'is_businessOverview_verified', False),
#                     getattr(user, 'is_businessDetails_verified', False),
#                     getattr(user, 'is_documents_verified', False)
#                 ]):
#                     user.is_allFields_verified = True

#     def _generate_tokens(self, user):
#         """Generate both JWT and custom auth tokens"""
#         # Generate custom auth token
#         auth_token = user.generate_auth_token()
        
#         # Generate JWT tokens
#         refresh = RefreshToken.for_user(user)
        
#         return {
#             'access': str(refresh.access_token),
#             'refresh': str(refresh),
#             'auth_token': auth_token
#         }

#     def _get_user_serializer(self, user, matched_index):
#         """Get the appropriate serializer for the user"""
#         if matched_index is not None and matched_index < len(EMPLOYEE_SERIALIZERS):
#             serializer_class = EMPLOYEE_SERIALIZERS[matched_index]
#             return serializer_class(user)
#         return Response(
#             {'error': 'Serializer not found for the user type.'},
#             status=status.HTTP_500_INTERNAL_SERVER_ERROR
#         )

#     def _get_plan_data(self, user):
#         """Get plan or permission data based on user role"""
#         if getattr(user, 'user_role', '') in ['company', 'individual']:
#             return get_plan_and_permissions(user.currentPlan) if user.currentPlan else None
#         else:
#             if getattr(user, 'roles_permissions', None):
#                 return get_staff_role_and_permissions(user.roles_permissions)
#             return {}


#present --
# class VerifyServiceProviderAPIView(APIView):
#     permission_classes = [AllowAny]

#     def post(self, request, format=None):
#         print('req.data:', request.data)
#         otp = request.data.get('otp')
#         contact = request.data.get('contact')
#         email = request.data.get('email', None)

#         if not otp or not contact:
#             return Response({'error': 'OTP and phone number are required'}, status=status.HTTP_400_BAD_REQUEST)

#         user = None
#         matched_index = None
#         for index, model in enumerate(EMPLOYEE_MODELS):
#             print('model:', model)
#             try:
#                 user = model.objects.get(contact=contact, otp=otp)
#                 matched_index = index
#                 print('user:', user)
#                 break
#             except model.DoesNotExist:
#                 continue
#         # Authenticate using our custom backend
#         user = authenticate(request, contact=contact, otp=otp)
#         if not user:
#             return Response({'error': 'Invalid OTP or phone number'}, status=status.HTTP_400_BAD_REQUEST)

#         # Step-based verification
#         if hasattr(user, 'current_step') and user.current_step == 0:
#             user.is_verified = True
#             user.is_active = True

#         elif hasattr(user, 'current_step') and user.current_step == 1:
#             user.is_email_verified = True
#             user.is_logged_in = True
#             user.activity_status = 'active'
#             if email:
#                 user.email = email

#             if (
#                 getattr(user, 'is_email_verified', False) and
#                 getattr(user, 'is_businessOverview_verified', False) and
#                 getattr(user, 'is_businessDetails_verified', False) and
#                 getattr(user, 'is_documents_verified', False)
#             ):
#                 user.is_allFields_verified = True

#         # Clear OTP
#         user.otp = None
#         user.otp_expiry = None
#         user.save()

#          # After successful verification:
#         user.generate_auth_token()  # Generate a new token
        
#         # Generate JWT tokens (optional, can use your custom token instead)
#         refresh = RefreshToken.for_user(user)
#         access_token = str(refresh.access_token)
#         refresh_token = str(refresh)

#         # # Save Firebase token
#         # FirebaseToken.objects.update_or_create(user=main_user, defaults={'token': access_token})
#         # Serialize user using matched serializer
#         if matched_index is not None:
#             serializer_class = EMPLOYEE_SERIALIZERS[matched_index]
#             serializer = serializer_class(user).data
#         else:
#             return Response({'error': 'Serializer not found for the user type.'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

#         # Fetch plan/permission
#         if user.user_role in ['company', 'individual']:
#             plan_data = get_plan_and_permissions(user.currentPlan) if user.currentPlan else None
#         else:
#             if user.roles_permissions:
#                 plan_data = get_staff_role_and_permissions(user.roles_permissions)
#             else:
#                 plan_data = {}
#             # print('user.roles_permissions', user.roles_permissions)
#             # plan_data = get_staff_role_and_permissions(user.roles_permissions) if user.roles_permissions else None
#             # print('plan_data2:', plan_data)

#         return Response({
#             'message': 'User verified successfully',
#             'userData': serializer,
#             'accessToken': access_token,
#             'refreshToken': refresh_token,
#             'userAbilities': [{"action": "manage", "subject": "all"}],
#             'plan_data': plan_data,
#             'user_role': serializer.get('user_role', 'serviceProvider')
#         }, status=status.HTTP_200_OK)


# 1
# class VerifyServiceProviderAPIView(APIView):
#     permission_classes = [AllowAny]

#     # def generate_user_token(self, user):
#     #     refresh = RefreshToken.for_user(user)
#     #     access_token = str(refresh.access_token)
#     #     bearer_token = f"Bearer {access_token}"
#     #     user.token = bearer_token
#     #     user.save()
#     #     return bearer_token

#     def post(self, request, format=None):
#         otp = request.data.get('otp')
#         contact = request.data.get('contact')
#         email = request.data.get('email')

#         if not otp or not contact:
#             return Response({'error': 'OTP and phone number are required'}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             user = MainUser.objects.get(otp=otp, contact=contact)
            
#             if user.current_step == 0:
#                 user.is_verified = True
#                 user.is_active = True
#                 # token = self.generate_user_token(user)
                
#             elif user.current_step == 1:
#                 user.is_email_verified = True
#                 user.is_logged_in = True
#                 user.activity_status = 'active'
#                 # Save the email after successful OTP verification
#                 if email:
#                     user.email = email

#                 if (user.is_email_verified and user.is_businessOverview_verified and
#                         user.is_businessDetails_verified and user.is_documents_verified):
#                     user.is_allFields_verified = True

#             user.otp = None
#             user.otp_expiry = None
#             token = generate_jwt_token(user)
            
#             firebase_token, created = FirebaseToken.objects.update_or_create(
#                 user=user,
#                 defaults={'token': token}
#             )
#             user.activity_status = 'active'
#             user.save()
            
#             user_data = ServiceProviderSerializer(user).data
            
#             plan_permissions = get_plan_and_permissions(user.currentPlan) if user.currentPlan else {}

#             user_data['currentPlan_data'] = plan_permissions


#             response_data = {
#                 'message': 'User verified successfully',
#                 'userData': user_data,
#                 'accessToken': token,
#                 'userAbilities': [{"action": "manage", "subject": "all"}],
#                 'plan_data': plan_permissions,  # Return plan data in the response
#                 'user_role': user.user_role
#             }

#             return Response(response_data, status=status.HTTP_200_OK)
#         except MainUser.DoesNotExist:
#             return Response({'error': 'Invalid OTP or phone number'}, status=status.HTTP_400_BAD_REQUEST)


#2nd
# class VerifyServiceProviderAPIView(APIView):
#     permission_classes = [AllowAny]

#     def post(self, request, format=None):
#         otp = request.data.get('otp')
#         contact = request.data.get('contact')
#         email = request.data.get('email')

#         if not otp or not contact:
#             return Response({'error': 'OTP and phone number are required'}, status=status.HTTP_400_BAD_REQUEST)

#         user = None
#         for model in EMPLOYEE_MODELS:
#             try:
#                 user = model.objects.get(otp=otp, contact=contact)
#                 break
#             except model.DoesNotExist:
#                 continue

#         if not user:
#             return Response({'error': 'Invalid OTP or phone number'}, status=status.HTTP_400_BAD_REQUEST)

#         # Step-wise verification logic
#         if hasattr(user, 'current_step') and user.current_step == 0:
#             user.is_verified = True
#             user.is_active = True

#         elif hasattr(user, 'current_step') and user.current_step == 1:
#             user.is_email_verified = True
#             user.is_logged_in = True
#             user.activity_status = 'active'

#             if email:
#                 user.email = email

#             # Mark all fields verified only if all individual checks are True
#             if (getattr(user, 'is_email_verified', False) and
#                 getattr(user, 'is_businessOverview_verified', False) and
#                 getattr(user, 'is_businessDetails_verified', False) and
#                 getattr(user, 'is_documents_verified', False)):
#                 user.is_allFields_verified = True

#         # Clear OTP fields
#         user.otp = None
#         user.otp_expiry = None

#         # Generate JWT token
#         token = generate_jwt_token(user)

#         # Save Firebase token
#         FirebaseToken.objects.update_or_create(
#             user=user,
#             defaults={'token': token}
#         )

#         user.activity_status = 'active'
#         user.save()

#         # Serialize user with LoginSerializer
#         serialized = LoginSerializer(user).data

#         # Fetch plan data (if applicable)
#         plan_data = get_plan_and_permissions(user.currentPlan) if hasattr(user, 'currentPlan') and user.currentPlan else {}

#         response_data = {
#             'message': 'User verified successfully',
#             'userData': serialized,
#             'accessToken': token,
#             'userAbilities': [{"action": "manage", "subject": "all"}],
#             'plan_data': plan_data,
#             'user_role': serialized.get('user_role', 'serviceProvider')
#         }

#         return Response(response_data, status=status.HTTP_200_OK)