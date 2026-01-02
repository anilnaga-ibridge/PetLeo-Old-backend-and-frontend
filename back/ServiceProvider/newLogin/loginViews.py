from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status
from django.utils import timezone
from datetime import timedelta
import random
from ServiceProvider.models import MainUser
from .serializers import LoginSerializer
from utils import send_otp_via_sms
from ..helpers import log_user_activity
from ..utils import get_role_and_permissions, get_plan_and_permissions
from ServiceProvider.newLogin.serializers import EMPLOYEE_MODELS


class LoginAPIView(APIView):
    permission_classes = [AllowAny]

    def delete_expired_otps(self):
        for model in EMPLOYEE_MODELS:
            model.objects.filter(otp_expiry__lt=timezone.now()).update(otp=None, otp_expiry=None)

    def post(self, request, format=None):
        self.delete_expired_otps()

        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        validated_data = serializer.validated_data
        contact = validated_data['contact']

        # Find user from EMPLOYEE_MODELS
        user = None
        for model in EMPLOYEE_MODELS:
            try:
                user = model.objects.get(contact=contact)
                user.is_verified = True # remove after the employee login set properly with this field
                break
            except model.DoesNotExist:
                continue

        if not user:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)

        if not user.is_verified:
            return Response({'error': 'User not verified. Please complete registration.'}, status=status.HTTP_403_FORBIDDEN)

        # Generate OTP
        otp = ''.join([str(random.randint(0, 9)) for _ in range(4)])
        user.otp = otp
        user.otp_created_at = timezone.now()
        user.otp_expiry = user.otp_created_at + timedelta(minutes=5)
        user.save()

        # Log login activity
        log_user_activity(user.id, 'Login', contact, 'success', 'OTP generated and sent')

        return Response({
            'user_data': validated_data,
            'status': True,
            'message': f"{otp}, A new OTP has been sent to your mobile number. Please enter it to verify.",
            'userAbilities': [{"action": "manage", "subject": "all"}],
        }, status=status.HTTP_200_OK)


# class LoginAPIView(APIView):
#     permission_classes = [AllowAny]

#     def delete_expired_otps(self):
#         expired_users = MainUser.objects.filter(otp_expiry__lt=timezone.now())
#         count = expired_users.count()
#         expired_users.update(otp=None, otp_expiry=None)
#         if count > 0:
#             print(f"Deleted {count} expired OTPs")

#     def post(self, request, format=None):
#         print('req.data', request.data)
#         self.delete_expired_otps()  # Clean up expired OTPs

#         serializer = LoginSerializer(data=request.data)
#         print('serializer', serializer)
#         print('serializer.is_valid()', serializer.is_valid())
#         print('serializer.err', serializer.errors)
#         if not serializer.is_valid():
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#         validated_data = serializer.validated_data
#         contact = validated_data.get('contact')

#         # At this point, LoginSerializer already validated and found the user.
#         user = None
#         for model in EMPLOYEE_MODELS:
#             try:
#                 user = model.objects.get(contact=contact)
#                 break
#             except model.DoesNotExist:
#                 continue

#         if not user:
#             return Response({
#                 'error': 'User does not exist. Please register first.'
#             }, status=status.HTTP_404_NOT_FOUND)

#         if not getattr(user, 'is_verified'):
#             print('user', user, getattr(user, 'is_verified'))
#             return Response({
#                 'error': 'User is not verified. Please verify your account through Registration first.'
#             }, status=status.HTTP_403_FORBIDDEN)

#         # Generate a 4-digit OTP
#         otp = ''.join([str(random.randint(0, 9)) for _ in range(4)])
#         user.otp = otp
#         user.otp_created_at = timezone.now()
#         user.otp_expiry = user.otp_created_at + timedelta(minutes=5)  # You can adjust expiry time
#         user.save()

#         # Generate JWT token (if needed)
#         token = generate_jwt_token(user)

#         # Fetch current plan and permissions if available
#         plan_data = None
#         if hasattr(user, 'currentPlan') and user.currentPlan:
#             plan_data = get_plan_and_permissions(user.currentPlan)

#         # Log login activity
#         log_user_activity(
#             user_id=user.id,
#             activity_type='Login',
#             contact=contact,
#             status='success',
#             message='OTP generated and sent'
#         )

#         # Prepare response
#         return Response({
#             'user_data': validated_data,  # Includes all necessary user details
#             'accessToken': token,
#             'status': True,
#             'message': f"{otp}, A new OTP has been sent to your mobile number. Please enter it to verify.",
#             'role_permissions': plan_data['services'] if plan_data else [],
#             'userAbilities': [{"action": "manage", "subject": "all"}],
#         }, status=status.HTTP_200_OK)


# class LoginAPIView(APIView):
#     permission_classes = [AllowAny]

#     def delete_expired_otps(self):
#         expired_otps = MainUser.objects.filter(otp_expiry__lt=timezone.now())
#         expired_count = expired_otps.count()
#         expired_otps.update(otp=None, otp_expiry=None)
#         if expired_count > 0:
#             print(f"Deleted {expired_count} expired OTPs")

#     def post(self, request, format=None):
#         self.delete_expired_otps()  # Clean up expired OTPs

#         serializer = LoginSerializer(data=request.data)
#         if not serializer.is_valid():
#             # log_user_activity(None, request.data.get('contact'), 'failure', 'Invalid data provided')
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#         contact = serializer.validated_data.get('contact')
        
#         existing_user = MainUser.objects.filter(contact=contact).first()

#         if not existing_user:
#             print('not-existing-user')
#             # log_user_activity(None, contact, 'failure', 'User does not exist')
#             # log_user_activity(
#             #     user_id=None,
#             #     activity_type='Login',
#             #     contact=contact,
#             #     status='Failed',
#             #     message='User does not exists'
#             # )
#             return Response({
#                 'error': 'User does not exist. Please register first.'
#             }, status=status.HTTP_404_NOT_FOUND)

#         if not existing_user.is_verified:
#             print('not-verified-user')
#             # log_user_activity(existing_user.id, contact, 'failure', 'User not verified')
#             return Response({
#                 'error': 'User is not verified. Please verify your account through Registration first.'
#             }, status=status.HTTP_403_FORBIDDEN)

#         # Generate a new OTP for the user
#         existing_user.otp = ''.join([str(random.randint(0, 9)) for _ in range(4)])
#         existing_user.otp_created_at = timezone.now()
#         existing_user.otp_expiry = existing_user.otp_created_at + timedelta(seconds=30)
#         existing_user.save()
#         # send_otp_via_sms(contact, existing_user.otp)
#         token = generate_jwt_token(existing_user)
#         print('existing_user.otp1', existing_user.otp)
#         # Fetch role and permission data
#         # role_data = None
#         # if existing_user.role:
#         #     role_data = get_role_and_permissions(existing_user.role)
        
#         # fetch plans and permissions
#         currentPlan_data = None
#         if existing_user.currentPlan:
#             currentPlan_data = get_plan_and_permissions(existing_user.currentPlan)

#         # Prepare user data for the response
#         user_data = {
#             'id': existing_user.id,
#             'contact': existing_user.contact,
#             'fullName': existing_user.fullName,
#             'user_role': existing_user.user_role,
#             'is_verified': existing_user.is_verified,
#             'is_email_verified': existing_user.is_email_verified,
#             'is_businessOverview_verified': existing_user.is_businessOverview_verified,
#             'is_businessDetails_verified': existing_user.is_businessDetails_verified,
#             'is_documents_verified': existing_user.is_documents_verified,
#             'is_allFields_verified': existing_user.is_allFields_verified,
#             'role_permissions': currentPlan_data['services'] if currentPlan_data else [],  # Include serialized services
#             # 'role_permissions_list': role_data.get('services', []),
#         }

#         # Log successful login
#         # log_user_activity(existing_user.id, contact, 'success', 'User logged in successfully')
#         log_user_activity(
#             user_id=existing_user.id,
#             activity_type='Login',
#             contact=contact,
#             status='success',
#             message='User logged in successfully'
#         )
#         print('existing_user.otp2', existing_user.otp)
#         # Return the response
#         return Response({
#             'user_data': user_data,
#             'accessToken': token,
#             'status': True,
#             'message': f"{existing_user.otp}, A new OTP has been sent to your mobile number. Please enter it to verify.",
#             'userAbilities': [{"action": "manage", "subject": "all"}],
#         }, status=status.HTTP_200_OK)


