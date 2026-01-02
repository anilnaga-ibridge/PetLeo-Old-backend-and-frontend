from datetime import timedelta
from django.core.mail import send_mail
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.utils.crypto import get_random_string
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from Customers.models import Customer
from Customers.serializers import CustomerSerializer
from ServiceProvider.models import MainUser
from .utils import send_password_creation_email
from django.utils import timezone
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed


class CustomerCreateAPIView(APIView):
    permission_classes=[AllowAny]
    
    def delete_expired_tokens(self):
        expired_tokens = Customer.objects.filter(reset_password_expiry__lt=timezone.now())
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
        password_reset_url = f"http://http://petleo.com:3002/serviceprovider/subuser/reset-password-v2/?token={token}"
        subject = "Create Your Password"
        message = f'Hello {fullname},\n\nPlease create your password using the link below:\n\n{password_reset_url}\n\nThank you!'
        from_email = 'noreply@example.com'
        recipient_list = [email]

        send_mail(subject, message, from_email, recipient_list, fail_silently=False)

    def post(self, request, *args, **kwargs):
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

        email = request.data.get('email')
        contact_number = request.data.get('contact')

        if Customer.objects.filter(email=email).exists():
            return Response({'error': 'Email already in use.'}, status=status.HTTP_400_BAD_REQUEST)

        if Customer.objects.filter(contact=contact_number).exists():
            return Response({'error': 'Contact number already in use.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            customer = Customer.objects.get(email=email, user=user)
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
        except Customer.DoesNotExist:
            serializer = CustomerSerializer(data=request.data, context={'user': user})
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
            customer = Customer.objects.get(pk=id, user=user)
        except Customer.DoesNotExist:
            return Response({'error': 'customer`s Id Not found.'}, status=status.HTTP_404_NOT_FOUND)

        email = request.data.get('email')
        contact = request.data.get('contact')

        if Customer.objects.filter(email=email).exclude(pk=id).exists():
            return Response({'error': 'Email already in use.'}, status=status.HTTP_400_BAD_REQUEST)

        if Customer.objects.filter(contact=contact).exclude(pk=id).exists():
            return Response({'error': 'Contact number already in use.'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = CustomerSerializer(customer, data=request.data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteCustomerAPIView(APIView):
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
            customer = Customer.objects.get(pk=id, user=user)
        except Customer.DoesNotExist:
            return Response({'error': 'Customer Not found.'}, status=status.HTTP_404_NOT_FOUND)

        customer.delete()
        return Response({'message': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class FetchAllCustomerListAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        # mainUserId = request.query_params.get('userId')
        page_size = int(request.data.get('page_size', 10))  # Default page_size is 10
        page = int(request.data.get('page', 1))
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
        customers = Customer.objects.filter(user=user).order_by('-createdAt')
        serializer = CustomerSerializer(customers, many=True, context={'user': user})

        if page_size == -1:
            return Response({
                'owners': serializer.data,
                'total_count': customers.count(),
                'page': 1,
                'page_size': 1

            }, status=status.HTTP_200_OK)

        paginator = Paginator(customers, page_size)
        total_count = paginator.count
        try:
            paginated_customers = paginator.page(page)
        except PageNotAnInteger:
            paginated_customers = paginator.page(1)
        except EmptyPage:
            paginated_customers = paginator.page(paginator.num_pages)

        paginated_customers_serializer = CustomerSerializer(paginated_customers, many=True,
                                                            context={'user': user})
        paginated_customers_data = paginated_customers_serializer.data
        return Response(
            {
                'owners': paginated_customers_data,
                'total_count': total_count,
                'page': page,
                'page_size': paginator.num_pages}, status=status.HTTP_200_OK)


class FetchCustomerByIdAPIView(APIView):
    permission_classes=[AllowAny]

    def post(self, request):
        # Expect 'id' to be provided in the request data for POST requests
        customer_id = request.query_params.get('id')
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

        if customer_id is None:
            return Response({'error': 'ID not provided.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            customer = Customer.objects.get(pk=customer_id, user=user)
        except Customer.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = CustomerSerializer(customer, context={'user': user})
        return Response(serializer.data, status=status.HTTP_200_OK)


class SwitchStatusesAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        id = request.data.get('id')
        customerStatus = request.data.get('status')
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
            customer = Customer.objects.get(pk=id, user=user)
        except Customer.DoesNotExist:
            return Response({'error': 'Customer not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = CustomerSerializer(customer, data=request.data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
