from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from ..models import MainUser
from .serializers import ServiceProviderSerializer


class VerifyServiceProviderAPIView(APIView):
    def generate_user_token(self, user):
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        bearer_token = f"Bearer {access_token}"
        user.token = bearer_token
        user.save()
        return bearer_token

    def post(self, request, format=None):
        otp = request.data.get('otp')
        contact = request.data.get('contact')
        email = request.data.get('email')

        if not otp or not contact:
            return Response({'error': 'OTP and phone number are required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(otp=otp, contact=contact)

            if user.current_step == 0:
                user.is_verified = True
                user.is_active = True
                token = self.generate_user_token(user)
            elif user.current_step == 1:
                user.is_email_verified = True
                user.is_logged_in = True
                user.status = 'Active'
                # Save the email after successful OTP verification
                if email:
                    user.email = email

                if (user.is_email_verified and user.is_businessOverview_verified and
                        user.is_businessDetails_verified and user.is_documents_verified):
                    user.is_allFields_verified = True

            user.otp = None
            user.otp_expiry = None
            user.save()

            user_data = ServiceProviderSerializer(user).data

            response_data = {
                'message': 'User verified successfully',
                'userData': user_data,
                'token': user.token,
                'userAbilities': [{"action": "manage", "subject": "all"}]
            }

            return Response(response_data, status=status.HTTP_200_OK)

        except MainUser.DoesNotExist:
            return Response({'error': 'Invalid OTP or phone number'}, status=status.HTTP_400_BAD_REQUEST)

