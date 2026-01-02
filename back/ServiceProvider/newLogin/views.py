from django.db.models import OuterRef, Subquery, F, Q, Exists
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q
from datetime import timedelta
from django.utils import timezone


from StaticServices.models import Services
from .serializers import (RegisterSerializer, FetchMainUserSerializer, UpdateMainUserSerializer,
                          ServicesChoicesSerializer)

from ServiceProvider.models import MainUser
import random
from ServiceProvider.utils import send_otp_via_sms
# from RolesAndPermissions.models import Roles
from ServiceProvider.helpers import log_user_activity
from ServiceProvider.newLogin.utils import create_employee_instance, EMPLOYEE_MODEL_MAP
from conf import settings
from django.core.mail import send_mail
from SuperAdmin.permissions import IsAuthenticatedOrSuperAdmin, IsSuperAdmin, IsSuperAdminOrActiveMainUser, IsSuperAdminOrVerifiedMainUser



class RegisterAPIView(APIView):
    permission_classes=[AllowAny]

    def delete_expired_otps(self):
        expired_otps = MainUser.objects.filter(otp_expiry__lt=timezone.now())
        expired_count = expired_otps.count()
        expired_otps.update(otp=None, otp_expiry=None)
        if expired_count > 0:
            print(f"Deleted {expired_count} expired OTPs")
    
    def send_otp_via_email(self, user, email):
        login_url = f"http://localhost:5173/serviceprovider/login"
        subject = "Create Your Password"
        message = f'Hello {user.fullName},\n\nPlease login using the link below:\n\n{login_url}\n\nThank you!'
        from_email = settings.EMAIL_HOST_USER
        recipient_list = [email]

        send_mail(subject, message, from_email, recipient_list, fail_silently=False)

    def post(self, request, format=None):
        serializer = RegisterSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        contact = serializer.validated_data.get('contact')
        user_role = request.data.get('user_role')
        email = request.data.get('email')
        service_ids = request.data.get('service_ids', [])

        try:
            user = MainUser.objects.get(contact=contact)

            # if Subuser.objects.filter(contact=contact).exists():
            #     return Response({
            #         'error': 'Phone number already exists in Subuser database.'
            #     }, status=status.HTTP_400_BAD_REQUEST)

            if user.is_verified:
                return Response({
                    'message': 'User with this contact is already verified.'
                }, status=status.HTTP_400_BAD_REQUEST)

            user.fullName = serializer.validated_data.get('fullName')
            user.otp = self.generate_otp()
            user.otp_created_at = timezone.now()
            user.otp_expiry = timezone.now() + timedelta(days=1)
            user.activity_status = 'pending'
            user.is_superadmin_registration = request.data.get('is_superadmin_registration', False)
            user.is_services_chosen = request.data.get('is_services_chosen', False)
            if user.is_superadmin_registration and email:
                user.is_verified = True
                user.email = email
                # self.send_otp_via_email(user, email)
            user.save()
            # send_otp_via_sms(contact, user.otp)

        except MainUser.DoesNotExist:
            user = serializer.save()
            user.fullName = serializer.validated_data.get('fullName')
            user.otp = self.generate_otp()
            user.otp_created_at = timezone.now()
            user.otp_expiry = timezone.now() + timedelta(seconds=30)
            user.activity_status = 'pending'
            user.is_superadmin_registration = request.data.get('is_superadmin_registration', False)
            user.is_services_chosen = request.data.get('is_services_chosen', False)
            if user.is_superadmin_registration and email:
                user.is_verified = True
                user.email = email
                # self.send_otp_via_email(user, email)
            user.save()
            # send_otp_via_sms(contact, user.otp)
            
            # 👇 Create entry in respective employee table
            if user_role and user_role.lower() in EMPLOYEE_MODEL_MAP:
                try:
                    create_employee_instance(user_role, {
                        "user": user,
                        "contact": contact,
                        "fullName": user.fullName
                    })
                except Exception as e:
                    print("Failed to create employee record:", str(e))

        if service_ids:
            services = Services.objects.filter(id__in=service_ids)
            user.services.set(services)

        # ✅ Always set role and user_role before response
        user.role = user_role
        user.user_role = user_role
        user.save()

        log_user_activity(
            user_id=user.id,
            activity_type='registration',
            contact=contact,
            status='success',
            message='User registered successfully'
        )

        user_data = self.get_user_data(user)

        return Response({
            'message': f'{user.otp}: Registration successful. An OTP has been sent to your mobile number. Please enter it to verify.',
            'user_data': user_data,
            'userAbilities': [{"action": "manage", "subject": "all"}],
            'roles': []
        }, status=status.HTTP_200_OK)

    def generate_otp(self):
        return ''.join([str(random.randint(0, 9)) for _ in range(4)])

    def get_user_data(self, user):
        services_data = ServicesChoicesSerializer(user.services.all(), many=True).data
        return {
            'id': user.id,
            'contact': user.contact,
            'services_data': services_data,
            'role': user.role,
            'is_services_chosen': user.is_services_chosen,
            'user_role': user.user_role,
            'fullName': user.fullName,
            'is_verified': user.is_verified,
            'is_email_verified': user.is_email_verified,
            'is_businessOverview_verified': user.is_businessOverview_verified,
            'is_businessDetails_verified': user.is_businessDetails_verified,
            'is_documents_verified': user.is_documents_verified,
            'is_allFields_verified': user.is_allFields_verified,
            'is_superadmin_registration': user.is_superadmin_registration,
        }


class FetchMainUserByID(APIView):
    permission_classes=[AllowAny]

    def post(self, request, format=None):
        id = request.query_params.get('id')
        if not id:
            return Response({'message': 'user ID is required in query parameters.'})

        try:
            user = MainUser.objects.get(id=id)
            serializer = FetchMainUserSerializer(user)  # Pass the user instance to the serializer
            return Response({'message': 'User Fetched successfully', 'user_data': serializer.data},
                            status=status.HTTP_200_OK)
        except MainUser.DoesNotExist:
            return Response({'message': 'User not found'}, status=status.HTTP_404_NOT_FOUND)


class UpdateMainUserAPIView(APIView):
    permission_classes=[AllowAny]

    def post(self, request):
        pk = request.query_params.get('id')
        try:
            user = MainUser.objects.get(pk=pk)
        except MainUser.DoesNotExist:
            return Response({'error': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = UpdateMainUserSerializer(user, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class FetchAllUsersAPIView(APIView):
    permission_classes=[AllowAny]
    def post(self, request, format=None):
        try:
            # Extracting request data
            page_size = int(request.data.get('page_size', -1))
            page = int(request.data.get('page', 1))
            plan_title = request.data.get('plan')
            role = request.data.get('role')
            status_filter = request.data.get('activity_status')
            search_query = request.data.get('q', '').strip().lower()

            # Fetching users and initializing filters
            users = MainUser.objects.all().order_by('-createdAt')
            filters = Q()

            # Applying filters dynamically
            if plan_title:
                filters &= Q(currentPlan__title__iexact=plan_title)  # Adjust field name to match your model
            if role:
                filters &= Q(user_role=role)
            if status_filter:
                filters &= Q(activity_status=status_filter)
            if search_query:
                filters &= (
                    Q(fullName__icontains=search_query) |
                    Q(contact__icontains=search_query) |
                    Q(email__icontains=search_query) |
                    Q(currentPlan__title__icontains=search_query) |
                    Q(user_role__icontains=search_query)
                    # Q(status__icontains=search_query)
                    )

            # Apply the filters if any are provided
            if filters:
                users = users.filter(filters)

            # Serialize and handle pagination
            if page_size == -1:
                # No pagination, return all filtered users
                serializer = RegisterSerializer(users, many=True)
                return Response({
                    'users': serializer.data,
                    'total_count': users.count(),
                    'page': 1,
                    'pages': 1,
                    'filters_applied': {
                        'plan_title': plan_title,
                        'role': role,
                        'activity_status': status_filter,
                    },
                }, status=status.HTTP_200_OK)

            # Paginate the data
            paginator = Paginator(users, page_size)
            total_count = paginator.count
            try:
                paginator_users = paginator.page(page)
            except PageNotAnInteger:
                paginator_users = paginator.page(1)
            except EmptyPage:
                paginator_users = paginator.page(paginator.num_pages)

            # Serialize paginated data
            paginator_users_serializer = RegisterSerializer(paginator_users, many=True)
            return Response({
                'users': paginator_users_serializer.data,
                'total_count': total_count,
                'pages': paginator.num_pages,
                'page': page,
                'filters_applied': {
                    'plan_title': plan_title,
                    'role': role,
                    'activity_status': status_filter,
                },
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        


"""class RegisterAPIView(APIView): 
    permission_classes = [AllowAny]

    def delete_expired_otps(self):
        expired_otps = MainUser.objects.filter(otp_expiry__lt=timezone.now())
        expired_count = expired_otps.count()
        expired_otps.update(otp=None, otp_expiry=None)
        if expired_count > 0:
            print(f"Deleted {expired_count} expired OTPs")

    def post(self, request, format=None):
        print('req.data', request.data)
        serializer = RegisterSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        contact = serializer.validated_data.get('contact')
        role_name = request.data.get('role_name')
        user_role = request.data.get('user_role')
        service_ids = request.data.get('service_ids', [])

        # try:
        #     role = Plans.objects.filter(role_name=role_name)
        # except Plans.DoesNotExist:
        #     return Response({
        #         'error': f"Plan '{role_name}' does not exist."
        #     }, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(contact=contact)

            if Subuser.objects.filter(contact=contact).exists():
                return Response({
                    'error': 'Phone number already exists in Subuser database.'
                }, status=status.HTTP_400_BAD_REQUEST)

            if user.is_verified:
                return Response({
                    'message': 'User with this contact is already verified.'
                }, status=status.HTTP_400_BAD_REQUEST)

            user.fullName = serializer.validated_data.get('fullName')
            user.otp = self.generate_otp()
            user.otp_created_at = timezone.now()
            user.otp_expiry = timezone.now() + timedelta(days=1)
            user.status = 'pending'
            user.is_superadmin_registration = request.data.get('is_superadmin_registration', False)
            user.is_services_chosen = request.data.get('is_services_chosen', False)
            if user.is_superadmin_registration:
                user.is_verified = True
            user.save()
            send_otp_via_sms(contact, user.otp)

        except MainUser.DoesNotExist:
            user = serializer.save()
            user.fullName = serializer.validated_data.get('fullName')
            user.otp = self.generate_otp()
            user.otp_created_at = timezone.now()
            user.otp_expiry = timezone.now() + timedelta(seconds=30)
            user.status = 'pending'
            user.is_superadmin_registration = request.data.get('is_superadmin_registration', False)
            user.is_services_chosen = request.data.get('is_services_chosen', False)
            if user.is_superadmin_registration:
                user.is_verified = True
            user.save()
            send_otp_via_sms(contact, user.otp)
        
        
                # For subusers: If user is employee (veterinarian, trainer, etc.)
        if user_role == 'subuser' and role_name:
            if not Subuser.objects.filter(contact=contact).exists():
                employee_data = {
                    'email': serializer.validated_data.get('email'),
                    'contact': contact,
                    'fullName': serializer.validated_data.get('fullName'),
                    'user': user,
                    'role': role_name,
                    'user_role': 'subuser',
                }

                if 'serviceFacility' in request.data:
                    employee_data['serviceFacility'] = request.data['serviceFacility']

                try:
                    create_employee_instance(role_name, employee_data)
                except Exception as e:
                    return Response({'error': f"Failed to register employee: {str(e)}"},
                                    status=status.HTTP_400_BAD_REQUEST)
            else:
                return Response({'error': 'Phone number already exists in Subuser database.'}, status=status.HTTP_400_BAD_REQUEST)


        if service_ids:
            services = Services.objects.filter(id__in=service_ids)
            user.services.set(services)

        user.role = role_name
        user.user_role = user_role
        user.save()

        log_user_activity(
            user_id=user.id,
            activity_type='registration',
            contact=contact,
            status='success',
            message='User registered successfully'
        )

        # role_details = get_role_and_permissions(role)
        # user_data = self.get_user_data(user, role_details)
        user_data = self.get_user_data(user)

        return Response({
            'message': 'Registration successful. An OTP has been sent to your mobile number. Please enter it to verify.',
            'user_data': user_data,
            # 'token': user.token,
            'userAbilities': [{"action": "manage", "subject": "all"}],
            'roles': []
        }, status=status.HTTP_200_OK)

    def generate_otp(self):
        return ''.join([str(random.randint(0, 9)) for _ in range(4)])

    def get_user_data(self, user):
        services_data = ServicesChoicesSerializer(user.services.all(), many=True).data
        return {
            'id': user.id,
            'contact': user.contact,
            'services_data': services_data,
            'role_name': user.role,
            'is_services_chosen': user.is_services_chosen,
            'user_role': user.user_role,
            'fullName': user.fullName,
            'is_verified': user.is_verified,
            'is_email_verified': user.is_email_verified,
            'is_businessOverview_verified': user.is_businessOverview_verified,
            'is_businessDetails_verified': user.is_businessDetails_verified,
            'is_documents_verified': user.is_documents_verified,
            'is_allFields_verified': user.is_allFields_verified,
            'is_superadmin_registration': user.is_superadmin_registration,
        }
"""