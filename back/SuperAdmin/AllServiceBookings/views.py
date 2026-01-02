from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q
from django.core.exceptions import ValidationError
import logging
from rest_framework.permissions import AllowAny, IsAuthenticated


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
from ServiceProvider.models import MainUser



class FetchAllServiceBookingsData(APIView):
    # allow_superadmin_unauthenticated = True
    permission_classes = [AllowAny]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def get_customer_and_pet_details(self, entry):
        customer_id = entry.get('customer')
        pet_id = entry.get('pet')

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
        
        user_id = entry.get('user')  # Assuming there's a 'user' field in the model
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
                entry['employeeDetail'] = worker_serializer(worker).data
            except worker_model.DoesNotExist:
                entry['employeeDetail'] = f'{worker_field.capitalize()} Not Found.'

        return entry
    
    def get_booking_user_details(self, entry):
        """Fetch MainUser details from booking"""
        user_id = entry.get('user')

        if user_id:
            try:
                user = MainUser.objects.get(pk=user_id)
                entry['mainUserDetail'] = RegisterSerializer(user).data
            except MainUser.DoesNotExist:
                entry['mainUserDetail'] = 'User Not Found.'

        return entry
    
    def attach_bookings_data(self, service_list, all_services):
        response_data = {}
        for service_name, model, serializer_class, worker_field, worker_model, worker_serializer in service_list:
            bookings = model.objects.all().order_by('-createdAt')
            serializer = serializer_class(bookings, many=True)

            for entry in serializer.data:
                entry['service'] = service_name
                entry = self.get_customer_and_pet_details(entry)
                entry = self.get_worker_details(entry, worker_field, worker_model, worker_serializer)
                # entry = self.get_booking_user_details(entry)
                serializable_entry = {
                    k: v for k, v in entry.items() if isinstance(v, (str, int, float, list, dict, type(None)))
                }
                all_services.append(serializable_entry)

            response_data[service_name.lower()] = serializer.data
        return response_data

    def post(self, request):
        page_size = int(request.data.get('page_size', -1))
        page = int(request.data.get('page', 1))
        search_query = request.data.get('q', '').strip()
        selected_status = request.data.get('status', None)
        selected_service = request.data.get('service', None)
        selected_customer = request.data.get('customer', None)
        selected_employee = request.data.get('employee', None)
        selected_paymentStatus = request.data.get('paymentStatus', None)
        
        services = [
            ('Boarding', Booking, BoardingBookingSerializer, 'boarder', Boarder, BoarderListSerializer), #'boarder'(case-sensitive from the model) should be same as the model
            ('Daycare', DayCareBookings, DayCareBookingsSerializer, 'daycareTaker', DaycareTaker, DaycareTakerSerializer),
            ('Grooming', GroomingBooking, GroomingBookingSerializer, 'groomer', Groomer, GroomerListSerializer),
            ('Training', TrainingBooking, TrainingBookingSerializer, 'trainer', Trainer, TrainerSerializer),
            ('Walking', WalkingBooking, WalkingBookingSerializer, 'walker', Walker, WalkerSerializer),
            ('Veterinary', VeterinaryBooking, VeterinaryBookingSerializer, 'veterinarian', Veterinarian, VeterinarianSerializer)
        ]


        all_services = []
        response_data = {}

        for service_name, model, serializer_class, worker_field, worker_model, worker_serializer in services:
            if selected_service and selected_service.lower() != service_name.lower():
                continue  # Skip this service if filtering by a specific service
            
            bookings = model.objects.all().order_by('-createdAt')

            # Apply customer filter
            # if selected_customer:
            #     bookings = bookings.filter(customer=selected_customer)

            # Apply employee filter
            if selected_employee and isinstance(selected_employee, (str, int)):  # Ensure it's an ID, not a dict
                bookings = bookings.filter(**{worker_field: selected_employee})
            elif isinstance(selected_employee, dict) and 'id' in selected_employee:  # Extract ID if it's an object
                bookings = bookings.filter(**{worker_field: selected_employee['id']})

            # Apply status filter
            if selected_status:
                bookings = bookings.filter(status=selected_status)
            
            if selected_paymentStatus:
                bookings = bookings.filter(paymentStatus=selected_paymentStatus)
            

            # Apply search filter
            if search_query:
                bookings = bookings.filter(
                    Q(customer__fullName__icontains=search_query) |
                    Q(**{f"{worker_field}__fullName__icontains": search_query}) |
                    Q(user__fullName__icontains=search_query) |
                    Q(user__email__icontains=search_query) |
                    Q(pet__petName__icontains=search_query)
                )

            serializer = serializer_class(bookings, many=True)
            
            for entry in serializer.data:
                entry['service'] = service_name
                # print(f"Processing booking for service: {service_name}, user_id: {entry.get('user')}")  # Debug line
                entry = self.get_customer_and_pet_details(entry)
                entry = self.get_worker_details(entry, worker_field, worker_model, worker_serializer)
                # entry = self.get_booking_user_details(entry)
                serializable_entry = {
                    k: v for k, v in entry.items() if isinstance(v, (str, int, float, list, dict, type(None)))
                }
                all_services.append(serializable_entry)

            response_data[service_name.lower()] = serializer.data

        if page_size == -1:
            total_count = len(all_services)
            return Response({
                'bookings': response_data,
                'total_count': total_count,
                'page': 1,
                'pages': 1,
            }, status=status.HTTP_200_OK)

        # Paginate filtered results
        paginator = Paginator(all_services, page_size)
        try:
            paginated_bookings = paginator.page(page)
        except PageNotAnInteger:
            paginated_bookings = paginator.page(1)
        except EmptyPage:
            paginated_bookings = paginator.page(paginator.num_pages)

        return Response({
            'bookings': list(paginated_bookings),
            'total_count': paginator.count,
            'page': page,
            'pages': paginator.num_pages
        }, status=status.HTTP_200_OK)

    # def post(self, request):
    #     page_size = int(request.data.get('page_size', -1))
    #     page = int(request.data.get('page', 1))

    #     services = [
    #         ('Boarding', Booking, BoardingBookingSerializer, 'boarder', Boarder, BoarderListSerializer),
    #         ('Daycare', DayCareBookings, DayCareBookingsSerializer, 'dayCaretaker', DaycareTaker, DaycareTakerSerializer),
    #         ('Grooming', GroomingBooking, GroomingBookingSerializer, 'groomer', Groomer, GroomerListSerializer),
    #         ('Training', TrainingBooking, TrainingBookingSerializer, 'trainer', Trainer, TrainerSerializer),
    #         ('Walking', WalkingBooking, WalkingBookingSerializer, 'walker', Walker, WalkerSerializer),
    #         ('Veterinary', VeterinaryBooking, VeterinaryBookingSerializer, 'veterinarian', Veterinarian, VeterinarianSerializer)
    #     ]

    #     all_services = []

    #     if page_size == -1:
    #         response_data = self.attach_bookings_data(services, all_services)
    #         total_count = sum(model.objects.count() for _, model, _, _, _, _ in services)
    #         return Response({
    #             'bookings': response_data,
    #             'total_count': total_count,
    #             'page': 1,
    #             'pages': 1,
    #         }, status=status.HTTP_200_OK)

    #     # Combine and paginate all services data
    #     response_data = self.attach_bookings_data(services, all_services)

    #     paginator = Paginator(all_services, page_size)
    #     try:
    #         paginated_bookings = paginator.page(page)
    #     except PageNotAnInteger:
    #         paginated_bookings = paginator.page(1)
    #     except EmptyPage:
    #         paginated_bookings = paginator.page(paginator.num_pages)

    #     return Response({
    #         'bookings': list(paginated_bookings),
    #         'total_count': paginator.count,
    #         'page': page,
    #         'pages': paginator.num_pages
    #     }, status=status.HTTP_200_OK)


class DeleteServiceBooking(APIView):
    # allow_superadmin_unauthenticated = True
    permission_classes = [AllowAny]
    # cache_timeout = 60 * 15  # 15 minutes
    def post(self, request):
        service_name = request.data.get('service_name')
        booking_id = request.data.get('id')
        if not service_name or not booking_id:
            return Response(
                {"error": "Service name and booking ID are required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Mapping service names to models
        services = {
            'boarding': Booking,
            'daycare': DayCareBookings,
            'grooming': GroomingBooking,
            'training': TrainingBooking,
            'walking': WalkingBooking,
            'veterinary': VeterinaryBooking,
        }

        # Get the model based on the service name
        model = services.get(service_name.lower())
        if not model:
            return Response(
                {"error": "Invalid service name."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Attempt to delete the booking
        try:
            booking = model.objects.get(pk=booking_id)
            booking.delete()
            return Response(
                {"message": f"{service_name.capitalize()} booking deleted successfully."},
                status=status.HTTP_204_NO_CONTENT
            )
        except model.DoesNotExist:
            return Response(
                {"error": f"{service_name.capitalize()} booking not found."},
                status=status.HTTP_404_NOT_FOUND
            )
        

class SwitchBookingStatusAPI(APIView):
    # allow_superadmin_unauthenticated = True
    permission_classes = [AllowAny]
    # cache_timeout = 60 * 15  # 15 minutes
    def post(self, request):
        service_name = request.data.get('service_name')
        booking_id = request.data.get('id')
        booking_status = request.data.get('status')
        payment_status = request.data.get('paymentStatus')

        # Validate input
        if not service_name or not booking_id:
            return Response(
                {"error": "Service name and booking ID are required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Define service models
        services = {
            'boarding': Booking,
            'daycare': DayCareBookings,
            'grooming': GroomingBooking,
            'training': TrainingBooking,
            'walking': WalkingBooking,
            'veterinary': VeterinaryBooking,
        }

        # Get the correct model
        model = services.get(service_name.lower())
        if not model:
            return Response(
                {"error": "Invalid service name."},
                status=status.HTTP_400_BAD_REQUEST
            )

        booking = model.objects.get(pk=booking_id)

        # Update fields if provided
        if booking_status is not None:
            booking.status = booking_status
        if payment_status is not None:
            booking.paymentStatus = payment_status

        # Save changes
        booking.save()

        return Response(
            {"message": f"{service_name.capitalize()} booking updated successfully."},
            status=status.HTTP_200_OK
        )
    