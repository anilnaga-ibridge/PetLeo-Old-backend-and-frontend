import random
from datetime import timedelta

from django.core.mail import send_mail
from django.urls import reverse
from django.utils.crypto import get_random_string
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth.hashers import make_password

from ..models import CustomerModel
from .serializers import CustomerSerializer
from ..utils import send_password_creation_email
from django.utils import timezone


class CustomerCreateAPIView(APIView):
    def delete_expired_tokens(self):
        expired_tokens = CustomerModel.objects.filter(reset_password_expiry__lt=timezone.now())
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

    def post(self, request, *args, **kwargs):
        email = request.data.get('email')
        contact_number = request.data.get('contact')

        try:
            customer = CustomerModel.objects.get(email=email)
            if not customer.is_verified:
                uid = urlsafe_base64_encode(force_bytes(customer.pk))
                token = get_random_string(length=32)
                customer.reset_password_token = token
                customer.reset_password_expiry = timezone.now() + timedelta(hours=1)
                customer.save()
                self.send_password_reset_link(email, token, customer.fullName)

                response_data = CustomerSerializer(customer).data
                return Response({
                    'message': 'A link to create your password has been sent to your email.',
                    'userData': response_data,
                    'userAbilities': [{"action": "manage", "subject": "all"}]
                }, status=status.HTTP_200_OK)
            else:
                return Response({
                    'message': 'User with this email is already verified.'
                }, status=status.HTTP_400_BAD_REQUEST)
        except CustomerModel.DoesNotExist:
            serializer = CustomerSerializer(data=request.data)
            if serializer.is_valid():
                customer = serializer.save()
                token = get_random_string(length=32)
                customer.reset_password_token = token
                customer.reset_password_expiry = timezone.now() + timedelta(hours=1)
                customer.save()
                # self.send_password_reset_link(email, token, customer.fullName)

                response_data = CustomerSerializer(customer).data
                return Response({'userData': response_data}, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateCustomerAPIView(APIView):
    def post(self, request):
        id = request.query_params.get('id')
        try:
            customer = CustomerModel.objects.get(pk=id)
        except CustomerModel.DoesNotExist:
            return Response({'detail': 'customer`s Id Not found.'}, status=status.HTTP_404_NOT_FOUND)

        email = request.data.get('email')
        contact = request.data.get('contact')

        if CustomerModel.objects.filter(email=email).exclude(pk=id).exists():
            return Response({'detail': 'Email already in use.'}, status=status.HTTP_400_BAD_REQUEST)

        if CustomerModel.objects.filter(contact=contact).exclude(pk=id).exists():
            return Response({'detail': 'Contact number already in use.'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = CustomerSerializer(customer, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteCustomerAPIView(APIView):
    def post(self, request):
        id = request.data.get('id')
        try:
            customer = CustomerModel.objects.get(pk=id)
        except CustomerModel.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        customer.delete()
        return Response({'detail': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class FetchAllCustomerListAPIView(APIView):
    def post(self, request):
        customers = CustomerModel.objects.all().order_by('-createdAt')
        serializer = CustomerSerializer(customers, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class FetchCustomerByIdAPIView(APIView):
    permission_classes = [AllowAny]  # Adjust permissions as needed

    def post(self, request):
        # Expect 'id' to be provided in the request data for POST requests
        customer_id = request.query_params.get('id')

        if customer_id is None:
            return Response({'detail': 'ID not provided.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            customer = CustomerModel.objects.get(pk=customer_id)
        except CustomerModel.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = CustomerSerializer(customer)
        return Response(serializer.data, status=status.HTTP_200_OK)


class SwitchStatusesAPIView(APIView):
    def post(self, request):
        id = request.data.get('id')
        customerStatus = request.data.get('status')

        try:
            customer = CustomerModel.objects.get(pk=id)
        except CustomerModel.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = CustomerSerializer(customer, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
