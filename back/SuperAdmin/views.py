import uuid
from django.db.models import Q
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from rest_framework.authtoken.models import Token
from rest_framework_simplejwt.tokens import RefreshToken

from Boarding.Boarder_list.serializers import BoarderListSerializer
from Boarding.models import Boarder
from Daycare.dayCareTaker.serializers import DaycareTakerSerializer
from Daycare.models import DaycareTaker
from Grooming.Groomer_list.serializers import GroomerListSerializer
from Grooming.models import Groomer
from PetSitterList.models import PetSitter
from PetSitterList.serializers import PetSitterSerializer
from StaticServices.serializers import ServicesChoicesSerializer
from StaticServices.models import Services
from Training.Trainer_list.serializers import TrainerListSerializer
from Training.models import Trainer
from Veterinary.models import Veterinarian
from Veterinary.veterinarian_list.serializers import VeterinarianListSerializer
from Walking.models import Walker
from Walking.walker.serializers import WalkerSerializer
from .models import SuperAdmin
from ServiceProvider.models import MainUser
from .serializers import SuperAdminLoginSerializer
from rest_framework.permissions import AllowAny
from utils import send_mail
from conf import settings
from django.utils.crypto import get_random_string
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.hashers import check_password
from ServiceProvider.newLogin.serializers import RegisterSerializer
from Customers.models import Customer
from Customers.serializers import CustomerSerializer
from Veterinary.veterinarian_list.serializers import VeterinarianListSerializer
from Backup.dynamic_backup import backup_user_and_related_data
from ServiceProvider.auth_utils.generateAndVerifyToken import TokenGenerator
from SuperAdmin.permissions import IsAuthenticatedOrSuperAdmin, IsSuperAdmin, IsSuperAdminOrActiveMainUser, IsSuperAdminOrVerifiedMainUser
from ServiceProvider.auth_utils.helpers import generate_jwt_token


class SuperAdminLoginAPIView(APIView):
    permission_classes = [AllowAny]
    
    def get_services_with_static_permissions(self):
        services = Services.objects.all()

        # Build a list of services with static permissions
        services_data = []
        for service in services:
            permissions = [
                {
                    "name": permission.name,
                    "value": permission.value,
                    "viewOnly": True,
                    "viewGlobally": True,
                    "create": True,
                    "edit": True,
                    "delete": True
                }
                for permission in service.permissions.all()
            ]

            services_data.append({
                "id": service.id,
                "service": service.display,
                "permissions": permissions,
                "name": service.display,
                "value": service.name
            })
        return services_data
   
    
    def post(self, request, format=None):
        serializer = SuperAdminLoginSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            password = serializer.validated_data['password']

            user = SuperAdmin.objects.filter(email=email).first()
            ('user:', user)
            
            if user and check_password(password, user.password):
                # Fetch all services and serialize them
                services = Services.objects.all()
                services_with_permissions = self.get_services_with_static_permissions()
                serialized_services = ServicesChoicesSerializer(services, many=True).data

                token = generate_jwt_token(user)
                return Response({
                    'accessToken': token,
                    'userData': {
                        'user_id': user.id,
                        'email': user.email,
                        'user_role': user.user_role,
                        'role': {
                            'services': serialized_services,
                        },
                         'services': services_with_permissions,
                    },
                    'userAbilities': [{"action": "manage", "subject": "all"}]
                }, status=status.HTTP_200_OK)
            return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteUserBySuperAdminAPIView(APIView):
    # allow_superadmin_unauthenticated = True
    permission_classes = [AllowAny]
    def post(self, request):
        id = request.query_params.get('id', None)
        if id is None:
            return Response({'error': 'User ID is required in parameters'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            user = MainUser.objects.get(id=uuid.UUID(id))
            # user = User.objects.get(id=uuid.UUID(id))
            user.delete()
            # user.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        # except (ServiceProvider.DoesNotExist, User.DoesNotExist):
        except MainUser.DoesNotExist:
            return Response({'error': 'User/ServiceProvider Not found'}, status=status.HTTP_404_NOT_FOUND)
    

class FetchAllServiceEmployeesData(APIView):
    permission_classes=[IsAuthenticatedOrSuperAdmin]
    
    def post(self, request):
        page_size = int(request.data.get('page_size', 10))  # Default to 10 per page
        page = int(request.data.get('page', 1))
        search_query = request.data.get('q', '').strip().lower()
        employee_status = request.data.get('status')
        service_role = request.data.get('role')
        employee_id = request.data.get('employee')

        # Define service models
        services = [
            ('dayCare', DaycareTaker, DaycareTakerSerializer),
            ('boarding', Boarder, BoarderListSerializer),
            ('grooming', Groomer, GroomerListSerializer),
            ('petSitter', PetSitter, PetSitterSerializer),
            ('training', Trainer, TrainerListSerializer),
            ('walking', Walker, WalkerSerializer),
            ('veterinary', Veterinarian, VeterinarianListSerializer)
        ]

        all_employees = []
        response_data = {}

        for service_name, model, serializer_class in services:
            queryset = model.objects.all().order_by('-createdAt')

            # Apply filters
            if employee_status:
                queryset = queryset.filter(status=employee_status)
            if service_role:
                queryset = queryset.filter(role=service_role)
            if employee_id:
                queryset = queryset.filter(id=employee_id)
            if search_query:
                queryset = queryset.filter(
                    Q(fullName__icontains=search_query) |  # Employee name search
                    Q(user__fullName__icontains=search_query)  # Search MainUser details
                )

            # Serialize data
            serializer = serializer_class(queryset, many=True)
            response_data[service_name] = serializer.data
            all_employees.extend(serializer.data)

        # Extract unique MainUser IDs from all employees
        user_ids = {employee['user'] for employee in all_employees if 'user' in employee}
        users = MainUser.objects.filter(id__in=user_ids)
        user_map = {user.id: RegisterSerializer(user).data for user in users}

        # Attach MainUser details to each employee
        for employee in all_employees:
            user_id = employee.get('user')
            employee['user_details'] = user_map.get(user_id, None)

        # Pagination
        paginator = Paginator(all_employees, page_size)
        try:
            paginated_employees = paginator.page(page)
        except PageNotAnInteger:
            paginated_employees = paginator.page(1)
        except EmptyPage:
            paginated_employees = paginator.page(paginator.num_pages)

        return Response(
            {
                'employees': list(paginated_employees),
                'total_count': paginator.count,
                'page': page,
                'pages': paginator.num_pages,
                'filtered_services': response_data  # Individual service results
            },
            status=status.HTTP_200_OK
        )


class ForgotPassword(APIView):
    permission_classes = [AllowAny]
    # allow_superadmin_unauthenticated = True
    def generate_user_token(self, user):
        refresh = RefreshToken.for_user(user)
        return str(refresh.access_token)

    def send_password_reset_link(self, email, token, fullname):
        password_reset_url = f"http://petleo.com:3002/superAdmin/reset-password-v2/?token={token}&&email={email}"
        subject = "Create Your Password"
        message = (
            f"Hello {fullname},\n\n"
            f"Please create your password using the link below:\n\n"
            f"{password_reset_url}\n\nThank you!"
        )
        from_email = settings.EMAIL_HOST_USER
        recipient_list = [email]

        send_mail(subject, message, from_email, recipient_list, fail_silently=False)

    def post(self, request):
        email = request.data.get('email')

        if email:
            try:
                super_admin = SuperAdmin.objects.get(email=email)
            except SuperAdmin.DoesNotExist:
                return Response({'error': 'Invalid Email address. Please provide a valid email!'}, 
                                status=status.HTTP_404_NOT_FOUND)

            token = get_random_string(length=32)
            super_admin.reset_password_token = token
            super_admin.reset_password_expiry = timezone.now() + timedelta(hours=1)
            self.send_password_reset_link(email, token, fullname=f'{super_admin.first_name + super_admin.last_name}')
            super_admin.save()
            
            return Response({'message': 'Email sent successfully'}, status=status.HTTP_200_OK)

        return Response({'error': 'Email is required'}, status=status.HTTP_400_BAD_REQUEST)         


class ResetPasswordAPIView(APIView):
    permission_classes = [AllowAny]
    # allow_superadmin_unauthenticated = True
    def post(self, request, format=None):
        password = request.data.get('newPassword')
        email = request.data.get('email')
        token = request.data.get('token')

        if email and token:
            try:
                user = SuperAdmin.objects.get(email=email, reset_password_token=token)
            except SuperAdmin.DoesNotExist:
                return Response({'error': 'Invalid token or email'}, status=status.HTTP_404_NOT_FOUND)

            if user.reset_password_expiry and timezone.now() > user.reset_password_expiry:
                return Response({'error': 'Token has expired'}, status=status.HTTP_400_BAD_REQUEST)

            if password:
                user.set_password(password)
                user.reset_password_token = None  # Invalidate token after successful reset
                user.reset_password_expiry = None
                user.save()

                send_mail(
                    'Password Reset Successful',
                    'Your password has been successfully reset.',
                    settings.EMAIL_HOST_USER,
                    [email],
                    fail_silently=False,
                )

                return Response({'message': 'Password reset successfully'}, status=status.HTTP_200_OK)
            else:
                return Response({'error': 'Password is required'}, status=status.HTTP_400_BAD_REQUEST)
        return Response({'error': 'Email and token are required'}, status=status.HTTP_400_BAD_REQUEST)


class DeleteMainUserAPIView(APIView):
    permission_classes = [AllowAny]
    # allow_superadmin_unauthenticated = True
    def post(self, request):
        print('req.data', request.data)
        # print(f"Request User: {request.user}")
        # print(f"Is Superuser: {getattr(request.user, 'is_superuser', None)}")
        # Extract mainUserId from query params
        main_user_id = request.query_params.get('main_userId')
        is_superuser = request.data.get('is_superuser')
        print('main_user_id, is_superuser', main_user_id, is_superuser)
        # superAdminId = request.query_params.get('userId')
        
        try:
            superAdmin = SuperAdmin.objects.get(is_superuser=is_superuser)
        except SuperAdmin.DoesNotExist:
            return Response({'error': 'Permission denied! Only superadmins can delete a user.'}, status=status.HTTP_403_FORBIDDEN) 
        
        
        # Validate if main_user_id is provided
        if not main_user_id:
            return Response({'error': 'main_userId is required!'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Parse and validate UUID
            main_user_uuid = uuid.UUID(main_user_id)
        except ValueError:
            return Response({'error': 'Invalid UUID format!'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Fetch the MainUser object by ID
            main_user = MainUser.objects.get(pk=main_user_uuid)
        except MainUser.DoesNotExist:
            return Response({'error': 'User not found!'}, status=status.HTTP_404_NOT_FOUND)

        # Delete the user
        main_user.delete()
        return Response({'message': 'User deleted successfully.'}, status=status.HTTP_200_OK)


class FetchAllCustomersAndPetsBySuperAdminAPIView(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]

    def post(self, request):
        page_size = int(request.data.get('page_size', 10))  # Default page_size is 10
        page = int(request.data.get('page', 1))
        search_query = request.data.get('q', '').strip().lower()

        customers = Customer.objects.all().order_by('-createdAt')
        total_count = customers.count()
        
        if search_query:
            customers = customers.filter(
                Q(fullName__icontains=search_query) |  # Employee name search
                Q(user__fullName__icontains=search_query)  # Search MainUser details
            )

        if page_size == -1:
            serializer = CustomerSerializer(customers, many=True)
            customers_data = serializer.data
        else:
            paginator = Paginator(customers, page_size)
            try:
                paginated_customers = paginator.page(page)
            except PageNotAnInteger:
                paginated_customers = paginator.page(1)
            except EmptyPage:
                paginated_customers = paginator.page(paginator.num_pages)

            serializer = CustomerSerializer(paginated_customers, many=True)
            customers_data = serializer.data

        # Extract unique user IDs from customers
        user_ids = {customer['user'] for customer in customers_data if 'user' in customer}

        # Fetch all MainUsers in a single query
        users = MainUser.objects.filter(id__in=user_ids)
        user_map = {user.id: RegisterSerializer(user).data for user in users}

        # Attach user details to each customer
        for customer in customers_data:
            user_id = customer.get('user')
            customer['user_details'] = user_map.get(user_id, None)

        return Response({
            'owners': customers_data,
            'total_count': total_count,
            'page': page,
            'page_size': paginator.num_pages if page_size != -1 else 1
        }, status=status.HTTP_200_OK)


# class DeleteMainUserAPIView(APIView):
#     def post(self, request):
#         # Extract the Authorization header
#         auth_header = get_authorization_header(request).decode('utf-8')
        
#         if not auth_header or not auth_header.startswith('Bearer '):
#             return Response({'error': 'Authorization header is missing or invalid!'}, status=status.HTTP_401_UNAUTHORIZED)

#         # Extract the token
#         token = auth_header.split(' ')[1]

#         # (Optional) Validate the token (e.g., JWT decoding, custom logic)
#         try:
#             # Replace this with your token validation logic
#             decoded_token = validate_token(token)  # You can implement this function
#         except AuthenticationFailed as e:
#             return Response({'error': str(e)}, status=status.HTTP_401_UNAUTHORIZED)

#         # Check if the user is a superuser
#         is_superuser = decoded_token.get('is_superuser')
#         if not is_superuser:
#             return Response({'error': 'Permission denied! Only superadmins can delete a user.'}, status=status.HTTP_403_FORBIDDEN)

#         # Extract `main_userId` from query params
#         main_user_id = request.query_params.get('main_userId')
        
#         # Validate if `main_userId` is provided
#         if not main_user_id:
#             return Response({'error': 'main_userId is required!'}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             # Parse and validate UUID
#             main_user_uuid = uuid.UUID(main_user_id)
#         except ValueError:
#             return Response({'error': 'Invalid UUID format!'}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             # Fetch the MainUser object by ID
#             main_user = MainUser.objects.get(pk=main_user_uuid)
#         except MainUser.DoesNotExist:
#             return Response({'error': 'User not found!'}, status=status.HTTP_404_NOT_FOUND)

#         # Delete the user
#         main_user.delete()
#         return Response({'message': 'User deleted successfully.'}, status=status.HTTP_200_OK)

# Example of a custom token validation function (if using JWT)
# def validate_token(token):
#     import jwt
#     from jwt.exceptions import InvalidTokenError

#     try:
#         # Replace 'your-secret-key' with your actual secret key
#         decoded_token = jwt.decode(token, 'your-secret-key', algorithms=['HS256'])
#         return decoded_token
#     except InvalidTokenError:
#         raise AuthenticationFailed('Invalid token!')
