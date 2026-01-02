from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q
from django.core.exceptions import ValidationError
import logging
from django.utils import timezone
from uuid import UUID

from ServiceProvider.newLogin.serializers import RegisterSerializer
from Boarding.Boarder_list.serializers import BoarderListSerializer
from Boarding.Boarding_bookings.serializers import BoardingBookingSerializer
from Boarding.models import Booking, Boarder
from Customers.models import Customer, Pet
from Customers.serializers import CustomerSerializer, PetSerializer
from Daycare.dayCareBookings.serializers import DayCareBookingsSerializer
from Daycare.dayCareTaker.serializers import DaycareTakerSerializer
from Daycare.models import DayCareBookings, DaycareTaker
from Grooming.Groomer_list.serializers import GroomerListSerializer
from Grooming.Grooming_Bookings.serializers import GroomingBookingSerializer
from Grooming.models import GroomingBooking, Groomer
from Training.TrainingBookings_list.serializers import TrainingBookingSerializer, TrainerSerializer
from Training.models import TrainingBooking, Trainer
from Veterinary.models import VeterinaryBooking, Veterinarian
from Veterinary.veterinary_bookings.serializers import VeterinaryBookingSerializer, VeterinarianSerializer
from Walking.models import WalkingBooking, Walker
from Walking.walker.serializers import WalkerSerializer
from Walking.walking_bookings.serializers import WalkingBookingSerializer
from Subscription.models import Subscription
from ServiceProvider.models import MainUser
from Plans.models import PlanChildServicePermission
from SuperAdmin.models import StaffRolesAndPermissions
from rest_framework.permissions import IsAuthenticated, AllowAny
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed


class FetchAllServiceBookingsDataByUserId(APIView):
    permission_classes=[AllowAny]

    def get_customer_and_pet_details(self, entry):
        customer_id = entry.get('customer')
        pet_id = entry.get('pet')
        user_id = entry.get('user')

        if customer_id:
            try:
                customer = Customer.objects.get(pk=customer_id)
                entry['customerDetail'] = CustomerSerializer(customer).data
            except Customer.DoesNotExist:
                entry['customerDetail'] = 'Customer Not Found.'

        if pet_id:
            try:
                pet = Pet.objects.get(pk=pet_id)
                entry['petDetail'] = PetSerializer(pet).data
            except Pet.DoesNotExist:
                entry['petDetail'] = 'Pet Not Found.'

        if user_id:
            try:
                user = MainUser.objects.get(pk=user_id)
                entry['userDetail'] = RegisterSerializer(user).data
            except MainUser.DoesNotExist:
                entry['userDetail'] = 'User Not Found.'

        return entry

    def get_worker_details(self, entry, worker_field, worker_model, worker_serializer):
        worker_id = entry.get(worker_field)
        if worker_id:
            try:
                worker = worker_model.objects.get(pk=worker_id)
                entry['serviceProvider_detail'] = worker_serializer(worker).data
            except worker_model.DoesNotExist:
                entry['serviceProvider_detail'] = f'{worker_field.capitalize()} Not Found.'
        return entry

    def get_main_user_and_permissions(self, user_id, subuserId):
        try:
            vet = Veterinarian.objects.get(id=subuserId)
            main_user = vet.user
            role = vet.roles_permissions

            perm = None
            if role:
                perm = StaffRolesAndPermissions.objects.filter(role=role).first()

            return main_user, True, vet, perm
        except Veterinarian.DoesNotExist:
            try:
                main_user = MainUser.objects.get(id=user_id)
                return main_user, False, None, None
            except MainUser.DoesNotExist:
                return None, False, None, None

    def post(self, request):
        # try:
        #     auth_data = get_user_from_token(request)
        #     user = auth_data['user']
        #     role = auth_data['user_role']
        #     user_id = auth_data['user_id']
        #     token_data = auth_data['token_data']
        # except AuthenticationFailed as e:
        #     return Response({'error': str(e)}, status=401)
        try:
            user_id = UUID(request.data.get('userId'))
        except (TypeError, ValueError):
            return Response({'error': 'Invalid UUID for userId'}, status=status.HTTP_400_BAD_REQUEST)
        subuserId = request.data.get('subuserId')
        
        # pagination and search filters
        selected_services = request.data.get('calendar', [])
        selected_services = [s.lower() for s in selected_services]
        page_size = int(request.data.get('page_size', -1))
        page = int(request.data.get('page', 1))
        search_query = request.data.get('q', '').strip()
        selected_status = request.data.get('status')
        selected_employee = request.data.get('employee')
        selected_payment_status = request.data.get('paymentStatus')

        if not user_id:
            return Response({'error': 'Invalid user ID'}, status=status.HTTP_400_BAD_REQUEST)

        main_user, is_subuser, vet, permissions = self.get_main_user_and_permissions(user_id, subuserId)
        if not main_user:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
        try:
            subscriptions = Subscription.objects.filter(
                user=main_user,
                status='active',
                end_date__gte=timezone.now().date()
            )
            
        except Subscription.DoesNotExist:
            return Response({'error': 'No active subscription found.'}, status=status.HTTP_404_NOT_FOUND)
        if is_subuser and permissions:
            allowed_services_qs = StaffRolesAndPermissions.objects.filter(
                role=vet.roles_permissions
            ).values_list('child_service__name', flat=True)
          
        else:
            allowed_services_qs = PlanChildServicePermission.objects.filter(
                plan__in=subscriptions.values_list('plan_id', flat=True)
            ).values_list('child_service__name', flat=True)
            
        services = [
            ('Boarding', Booking, BoardingBookingSerializer, 'boarder', Boarder, BoarderListSerializer),
            ('Daycare', DayCareBookings, DayCareBookingsSerializer, 'daycareTaker', DaycareTaker, DaycareTakerSerializer),
            ('Grooming', GroomingBooking, GroomingBookingSerializer, 'groomer', Groomer, GroomerListSerializer),
            ('Training', TrainingBooking, TrainingBookingSerializer, 'trainer', Trainer, TrainerSerializer),
            ('Walking', WalkingBooking, WalkingBookingSerializer, 'walker', Walker, WalkerSerializer),
            ('Veterinary', VeterinaryBooking, VeterinaryBookingSerializer, 'veterinarian', Veterinarian, VeterinarianSerializer)
        ]

        all_services = []

        for service_name, model, serializer_class, worker_field, worker_model, worker_serializer in services:
            if service_name.lower() not in selected_services:
                continue

            if not any(service_name.lower() in s.lower() for s in allowed_services_qs):
                continue

            # Permission-based filtering
            if is_subuser:
                if permissions and permissions.can_view_globally:
                    bookings = model.objects.filter(user=main_user)
                elif permissions and permissions.can_view:
                    bookings = model.objects.filter(user=main_user, **{worker_field: vet.id})
                else:
                    continue  # No permission to view
            else:
                bookings = model.objects.filter(user=main_user)

            # Apply filters
            if selected_employee:
                employee_id = selected_employee.get('id') if isinstance(selected_employee, dict) else selected_employee
                bookings = bookings.filter(**{worker_field: employee_id})

            if selected_status:
                bookings = bookings.filter(status=selected_status)

            if selected_payment_status:
                bookings = bookings.filter(paymentStatus=selected_payment_status)

            if search_query:
                bookings = bookings.filter(
                    Q(customer__fullName__icontains=search_query) |
                    Q(**{f"{worker_field}__fullName__icontains": search_query}) |
                    Q(user__fullName__icontains=search_query) |
                    Q(user__email__icontains=search_query) |
                    Q(pet__petName__icontains=search_query)
                )

            serializer = serializer_class(bookings.order_by('-createdAt'), many=True)
            for entry in serializer.data:
                entry['service'] = service_name
                entry = self.get_customer_and_pet_details(entry)
                entry = self.get_worker_details(entry, worker_field, worker_model, worker_serializer)
                serializable_entry = {
                    k: v for k, v in entry.items() if isinstance(v, (str, int, float, list, dict, type(None)))
                }
                all_services.append(serializable_entry)

        if page_size == -1:
            return Response({
                'bookings': all_services,
                'total_count': len(all_services),
                'page': 1,
                'pages': 1,
            }, status=status.HTTP_200_OK)

        paginator = Paginator(all_services, page_size)
        try:
            paginated_bookings = paginator.page(page)
        except (PageNotAnInteger, EmptyPage):
            paginated_bookings = paginator.page(1)

        return Response({
            'bookings': list(paginated_bookings),
            'total_count': paginator.count,
            'page': page,
            'pages': paginator.num_pages,
        }, status=status.HTTP_200_OK)


#2
# class FetchAllServiceBookingsDataByUserId(APIView):

#     def get_customer_and_pet_details(self, entry):
#         customer_id = entry.get('customer')
#         pet_id = entry.get('pet')

#         if customer_id:
#             try:
#                 customer = Customer.objects.get(pk=customer_id)
#                 entry['customerDetail'] = CustomerSerializer(customer).data
#             except Customer.DoesNotExist:
#                 entry['customerDetail'] = 'Customer Not Found.'

#         if pet_id:
#             try:
#                 pet = Pet.objects.get(pk=pet_id)
#                 entry['petDetail'] = PetSerializer(pet).data
#             except Pet.DoesNotExist:
#                 entry['petDetail'] = 'Pet Not Found.'

#         user_id = entry.get('user')
#         if user_id:
#             try:
#                 user = MainUser.objects.get(pk=user_id)
#                 entry['userDetail'] = RegisterSerializer(user).data
#             except MainUser.DoesNotExist:
#                 entry['userDetail'] = 'User Not Found.'

#         return entry

#     def get_worker_details(self, entry, worker_field, worker_model, worker_serializer):
#         worker_id = entry.get(worker_field)

#         if worker_id:
#             try:
#                 worker = worker_model.objects.get(pk=worker_id)
#                 entry['serviceProvider_detail'] = worker_serializer(worker).data
#             except worker_model.DoesNotExist:
#                 entry['serviceProvider_detail'] = f'{worker_field.capitalize()} Not Found.'

#         return entry

#     def post(self, request):
#         userId = request.query_params.get('userId')
#         subuserId = request.data.get('subuserId')
#         print('userId, subuserId:', userId, subuserId)

#         selected_services = request.data.get('calendar', [])
#         if not selected_services:
#             return Response({
#                 'bookings': [],
#                 'total_count': 0,
#                 'page': 1,
#                 'pages': 1
#             }, status=status.HTTP_200_OK)

#         selected_services = [s.lower() for s in selected_services]

#         if not userId:
#             return Response({'error': 'Invalid user-id'}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             user = MainUser.objects.get(pk=userId)
#         except MainUser.DoesNotExist:
#             return Response({'error': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)

#         try:
#             subscriptions = Subscription.objects.filter(
#                 user_id=user,
#                 status='active',
#                 end_date__gte=timezone.now().date()
#             )
#         except Subscription.DoesNotExist:
#             return Response({'error': 'No active subscription found for the user.'}, status=status.HTTP_404_NOT_FOUND)

#         allowed_services_qs = PlanChildServicePermission.objects.filter(
#             plan__in=subscriptions.values_list('plan_id', flat=True)
#         ).values_list('child_service__name', flat=True)

#         page_size = int(request.data.get('page_size', -1))
#         page = int(request.data.get('page', 1))
#         search_query = request.data.get('q', '').strip()
#         selected_status = request.data.get('status')
#         selected_employee = request.data.get('employee')
#         selected_paymentStatus = request.data.get('paymentStatus')

        # services = [
        #     ('Boarding', Booking, BoardingBookingSerializer, 'boarder', Boarder, BoarderListSerializer),
        #     ('Daycare', DayCareBookings, DayCareBookingsSerializer, 'daycareTaker', DaycareTaker, DaycareTakerSerializer),
        #     ('Grooming', GroomingBooking, GroomingBookingSerializer, 'groomer', Groomer, GroomerListSerializer),
        #     ('Training', TrainingBooking, TrainingBookingSerializer, 'trainer', Trainer, TrainerSerializer),
        #     ('Walking', WalkingBooking, WalkingBookingSerializer, 'walker', Walker, WalkerSerializer),
        #     ('Veterinary', VeterinaryBooking, VeterinaryBookingSerializer, 'veterinarian', Veterinarian, VeterinarianSerializer)
        # ]

#         all_services = []

#         for service_name, model, serializer_class, worker_field, worker_model, worker_serializer in services:
#             if selected_services and service_name.lower() not in selected_services:
#                 continue

#             if not any(service_name.lower() in s.lower() for s in allowed_services_qs):
#                 continue

#             # If subuserId is given, filter by that user; otherwise include all bookings under main user
#             if subuserId:
#                 bookings = model.objects.filter(user_id=subuserId)
#             else:
#                 bookings = model.objects.filter(
#                     Q(user=user)
#                 )

#             bookings = bookings.order_by('-createdAt')

#             if selected_employee and isinstance(selected_employee, (str, int)):
#                 bookings = bookings.filter(**{worker_field: selected_employee})
#             elif isinstance(selected_employee, dict) and 'id' in selected_employee:
#                 bookings = bookings.filter(**{worker_field: selected_employee['id']})

#             if selected_status:
#                 bookings = bookings.filter(status=selected_status)

#             if selected_paymentStatus:
#                 bookings = bookings.filter(paymentStatus=selected_paymentStatus)

#             if search_query:
#                 bookings = bookings.filter(
#                     Q(customer__fullName__icontains=search_query) |
#                     Q(**{f"{worker_field}__fullName__icontains": search_query}) |
#                     Q(user__fullName__icontains=search_query) |
#                     Q(user__email__icontains=search_query) |
#                     Q(pet__petName__icontains=search_query)
#                 )

#             serializer = serializer_class(bookings, many=True)

#             for entry in serializer.data:
#                 entry['service'] = service_name
#                 entry = self.get_customer_and_pet_details(entry)
#                 entry = self.get_worker_details(entry, worker_field, worker_model, worker_serializer)

#                 serializable_entry = {
#                     k: v for k, v in entry.items() if isinstance(v, (str, int, float, list, dict, type(None)))
#                 }
#                 all_services.append(serializable_entry)

#         if page_size == -1:
#             total_count = len(all_services)
#             return Response({
#                 'bookings': all_services,
#                 'total_count': total_count,
#                 'page': 1,
#                 'pages': 1,
#             }, status=status.HTTP_200_OK)

#         paginator = Paginator(all_services, page_size)
#         try:
#             paginated_bookings = paginator.page(page)
#         except PageNotAnInteger:
#             paginated_bookings = paginator.page(1)
#         except EmptyPage:
#             paginated_bookings = paginator.page(paginator.num_pages)

#         return Response({
#             'bookings': list(paginated_bookings),
#             'total_count': paginator.count,
#             'page': page,
#             'pages': paginator.num_pages
#         }, status=status.HTTP_200_OK)


#1
# class FetchAllServiceBookingsDataByUserId(APIView):

#     def get_customer_and_pet_details(self, entry):
#         customer_id = entry.get('customer')
#         pet_id = entry.get('pet')

#         if customer_id:
#             try:
#                 customer = Customer.objects.get(pk=customer_id)
#                 entry['customerDetail'] = CustomerSerializer(customer).data
#             except Customer.DoesNotExist:
#                 entry['customerDetail'] = 'Customer Not Found.'

#         if pet_id:
#             try:
#                 pet = Pet.objects.get(pk=pet_id)
#                 entry['petDetail'] = PetSerializer(pet).data
#             except Pet.DoesNotExist:
#                 entry['petDetail'] = 'Pet Not Found.'
        
#         user_id = entry.get('user')  # Assuming there's a 'user' field in the model
#         if user_id:
#             try:
#                 user = MainUser.objects.get(pk=user_id)
#                 entry['userDetail'] = RegisterSerializer(user).data
#             except MainUser.DoesNotExist:
#                 entry['userDetail'] = 'User Not Found.'


#         return entry

#     def get_worker_details(self, entry, worker_field, worker_model, worker_serializer):
#         worker_id = entry.get(worker_field)

#         if worker_id:
#             try:
#                 worker = worker_model.objects.get(pk=worker_id)
#                 entry['serviceProvider_detail'] = worker_serializer(worker).data
#             except worker_model.DoesNotExist:
#                 entry['serviceProvider_detail'] = f'{worker_field.capitalize()} Not Found.'

#         return entry
    
#     def get_booking_user_details(self, entry):
#         """Fetch MainUser details from booking"""
#         user_id = entry.get('user')

#         if user_id:
#             try:
#                 user = MainUser.objects.get(pk=user_id)
#                 entry['mainUserDetail'] = RegisterSerializer(user).data
#             except MainUser.DoesNotExist:
#                 entry['mainUserDetail'] = 'User Not Found.'

#         return entry
    
#     def attach_bookings_data(self, service_list, all_services):
#         response_data = {}
#         for service_name, model, serializer_class, worker_field, worker_model, worker_serializer in service_list:
#             bookings = model.objects.all().order_by('-createdAt')
#             serializer = serializer_class(bookings, many=True)

#             for entry in serializer.data:
#                 entry['service'] = service_name
#                 entry = self.get_customer_and_pet_details(entry)
#                 entry = self.get_worker_details(entry, worker_field, worker_model, worker_serializer)
#                 # entry = self.get_booking_user_details(entry)
#                 serializable_entry = {
#                     k: v for k, v in entry.items() if isinstance(v, (str, int, float, list, dict, type(None)))
#                 }
#                 all_services.append(serializable_entry)

#             # response_data[service_name.lower()] = serializer.data
#             # response_data = serializer.data
#         return all_services

#     def post(self, request):
#         userId = request.query_params.get('userId')
#         subuserId = request.data.get('subuserId', None)
        
#         print('userId, subuserId:', userId, subuserId)
        
#         selected_services = request.data.get('calendar', [])
#         if not selected_services:
#             return Response({
#             'bookings': [],
#             'total_count': 0,
#             'page': 1,
#             'pages': 1
#         }, status=status.HTTP_200_OK)
    
#         selected_services = [s.lower() for s in selected_services]  # normalize for comparison
#         if not userId:
#             return Response({'error': 'Invalid user-id'}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             user = MainUser.objects.get(pk=userId)
#         except MainUser.DoesNotExist:
#             return Response({'error': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)

#         # Get active subscription for user
#         try:
#             subscriptions = Subscription.objects.filter(
#             user_id=user,
#             status='active',
#             end_date__gte=timezone.now().date())
#         except Subscription.DoesNotExist:
#             return Response({'error': 'No active subscription found for the user.'}, status=status.HTTP_404_NOT_FOUND)

#         # Collect all allowed services from all active subscriptions
#         allowed_services_qs = PlanChildServicePermission.objects.filter(
#             plan__in=subscriptions.values_list('plan_id', flat=True)
#         ).values_list('child_service__name', flat=True)

#         page_size = int(request.data.get('page_size', -1))
#         page = int(request.data.get('page', 1))
#         search_query = request.data.get('q', '').strip()
#         selected_status = request.data.get('status', None)
#         selected_employee = request.data.get('employee', None)
#         selected_paymentStatus = request.data.get('paymentStatus', None)
        
#         services = [
#             ('Boarding', Booking, BoardingBookingSerializer, 'boarder', Boarder, BoarderListSerializer), #'boarder'(case-sensitive from the model) should be same as the model
#             ('Daycare', DayCareBookings, DayCareBookingsSerializer, 'daycareTaker', DaycareTaker, DaycareTakerSerializer),
#             ('Grooming', GroomingBooking, GroomingBookingSerializer, 'groomer', Groomer, GroomerListSerializer),
#             ('Training', TrainingBooking, TrainingBookingSerializer, 'trainer', Trainer, TrainerSerializer),
#             ('Walking', WalkingBooking, WalkingBookingSerializer, 'walker', Walker, WalkerSerializer),
#             ('Veterinary', VeterinaryBooking, VeterinaryBookingSerializer, 'veterinarian', Veterinarian, VeterinarianSerializer)
#         ]

#         all_services = []
        
#         for service_name, model, serializer_class, worker_field, worker_model, worker_serializer in services:
#             # if selected_services and selected_services.lower() != service_name.lower():
#             #     continue  # Skip this service if filtering by a specific service
#              # Filter out services not selected from the UI
#             if selected_services and service_name.lower() not in selected_services:
#                 continue

#             if not any(service_name.lower() in s.lower() for s in allowed_services_qs):
#                 continue
            
#             # if not any(service_name.lower() in s.lower() for s in allowed_services_qs):
#             #     continue
#             bookings = model.objects.filter(user=user).order_by('-createdAt')

#             # Apply customer filter
#             # if selected_customer:
#             #     bookings = bookings.filter(customer=selected_customer)

#             # Apply employee filter
#             if selected_employee and isinstance(selected_employee, (str, int)):  # Ensure it's an ID, not a dict
#                 bookings = bookings.filter(**{worker_field: selected_employee})
#             elif isinstance(selected_employee, dict) and 'id' in selected_employee:  # Extract ID if it's an object
#                 bookings = bookings.filter(**{worker_field: selected_employee['id']})

#             # Apply status filter
#             if selected_status:
#                 bookings = bookings.filter(status=selected_status)
            
#             if selected_paymentStatus:
#                 bookings = bookings.filter(paymentStatus=selected_paymentStatus)
            

#             # Apply search filter
#             if search_query:
#                 bookings = bookings.filter(
#                     Q(customer__fullName__icontains=search_query) |
#                     Q(**{f"{worker_field}__fullName__icontains": search_query}) |
#                     Q(user__fullName__icontains=search_query) |
#                     Q(user__email__icontains=search_query) |
#                     Q(pet__petName__icontains=search_query)
#                 )

#             serializer = serializer_class(bookings, many=True)
            
#             for entry in serializer.data:
#                 entry['service'] = service_name
#                 # print(f"Processing booking for service: {service_name}, user_id: {entry.get('user')}")  # Debug line
#                 entry = self.get_customer_and_pet_details(entry)
#                 entry = self.get_worker_details(entry, worker_field, worker_model, worker_serializer)
#                 # entry = self.get_booking_user_details(entry)
#                 serializable_entry = {
#                     k: v for k, v in entry.items() if isinstance(v, (str, int, float, list, dict, type(None)))
#                 }
#                 all_services.append(serializable_entry)

#             # response_data[service_name.lower()] = serializer.data
#             # response_data = serializer.data

#         if page_size == -1:
#             total_count = len(all_services)
#             return Response({
#                 'bookings': all_services,
#                 'total_count': total_count,
#                 'page': 1,
#                 'pages': 1,
#             }, status=status.HTTP_200_OK)

#         # Paginate filtered results
#         paginator = Paginator(all_services, page_size)
#         try:
#             paginated_bookings = paginator.page(page)
#         except PageNotAnInteger:
#             paginated_bookings = paginator.page(1)
#         except EmptyPage:
#             paginated_bookings = paginator.page(paginator.num_pages)
#         return Response({
#             'bookings': list(paginated_bookings),
#             'total_count': paginator.count,
#             'page': page,
#             'pages': paginator.num_pages
#         }, status=status.HTTP_200_OK)
        