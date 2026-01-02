from datetime import datetime

from django.core.exceptions import ObjectDoesNotExist, ValidationError
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from uuid import UUID

from ServiceProvider.models import MainUser
from Training.models import (Trainer, TrainingBooking, TrainingServiceFacility, Customer, Pet)
from Customers.serializers import CustomerSerializer
from Customers.pets.serializers import PetSerializer
from utils import send_sms, send_booking_confirmation_sms,  check_overlapping_bookings
from Training.TrainingBookings_list.serializers import (TrainingBookingSerializer, TrainingServiceFacilitySerializer,
                                                        PetSerializer, CustomerSerializer)
from Training.Trainer_list.serializers import TrainerListSerializer
from SuperAdmin.models import StaffRoles, StaffRolesAndPermissions
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed


class CreateTrainingBookingAPIView(APIView):
    permission_classes=[AllowAny]

    def post(self, request, *args, **kwargs):
        full_data = request.data
        # Extract data from request
        trainer_id = full_data.get('trainerId')
        customer_id = full_data.get('customerId')
        pet_id = full_data.get('petId')
        service_id = full_data.get('trainingServiceFacility')
        duration_id = full_data.get('duration')
        price = full_data.get('price', '')  # Handle empty price
        additional_info = full_data.get('additionalInfo')
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            main_user_id = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)
        # main_user_id = request.query_params.get('userId')
        
        # Validate `mainUserId`
        if not main_user_id:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=main_user_id)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        # Validate UUIDs
        try:
            UUID(trainer_id)
            UUID(customer_id)
            UUID(pet_id)
        except (ValueError, TypeError):
            return Response({"error": "One or more IDs are not valid UUIDs."}, status=status.HTTP_400_BAD_REQUEST)

        # Validate Foreign Keys
        try:
            trainer = Trainer.objects.get(id=trainer_id, user=user)
            customer = Customer.objects.get(pk=customer_id, user=user)
            pet = Pet.objects.get(pk=pet_id, user=user)
            service = TrainingServiceFacility.objects.get(pk=service_id, user=user)
        except Trainer.DoesNotExist:
            return Response({'error': 'Trainer not found.'}, status=status.HTTP_400_BAD_REQUEST)
        except Customer.DoesNotExist:
            return Response({'error': 'Customer not found.'}, status=status.HTTP_400_BAD_REQUEST)
        except Pet.DoesNotExist:
            return Response({'error': 'Pet not found.'}, status=status.HTTP_400_BAD_REQUEST)
        except TrainingServiceFacility.DoesNotExist:
            return Response({'error': 'Service not found.'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Convert booking date and time to datetime objects
        booking_start = datetime.strptime(request.data.get('booking_start'), '%Y-%m-%d %H:%M')
        booking_end = datetime.strptime(request.data.get('booking_end'), '%Y-%m-%d %H:%M')
        
        if check_overlapping_bookings(user, booking_start, booking_end):
            return Response({"error": "There is already an overlapping booking for this service provider."}, status=400)
        
        if booking_end <= booking_start:
                return Response({'error': 'Drop-off date must be after pickup date.'}, status=status.HTTP_400_BAD_REQUEST)

        # Check for trainer conflicts
        conflicting_boarder_booking = TrainingBooking.objects.filter(
            trainer=trainer,
            status__in=['pending', 'confirmed', 'in_progress'],
            booking_start__lt=booking_end,
            booking_end__gt=booking_start
        ).exists()

        if conflicting_boarder_booking:
            return Response({'error': 'Boarder is not available for the selected date and time range.'},
                            status=status.HTTP_400_BAD_REQUEST)

        # Check for pet conflicts
        conflicting_pet_booking = TrainingBooking.objects.filter(
            pet=pet,
            status__in=['pending', 'confirmed', 'in_progress'],
            booking_start__lt=booking_end,
            booking_end__gt=booking_start
        ).exists()

        if conflicting_pet_booking:
            return Response({'error': f"{pet.petName or 'The pet'} already has a booking on the selected date."},
                            status=status.HTTP_400_BAD_REQUEST)

        
        # if TrainingBooking.objects.filter(trainer=trainer, booking_start=booking_start, booking_end=booking_end).exists():
        #     return Response({'error': f'The {trainer.fullName} already has a booking at the selected date and time. Please choose a different Groomer or Booking Date or time!'}, status=status.HTTP_400_BAD_REQUEST)
            
        # if TrainingBooking.objects.filter(pet=pet, booking_start=booking_start, booking_end=booking_end).exists():
        #     return Response({'error': f'The {trainer.fullName} already has a booking at the selected date and time.'}, status=status.HTTP_400_BAD_REQUEST)
        
        # booking_date_time = datetime.strptime(full_data.get('booking_date_time', '%Y-%m-%d %H:%M'))
        
        # if TrainingBooking.objects.filter(trainer=trainer, booking_date_time=booking_date_time).exists():
        #     return Response({'error': f'The {trainer.fullName} already has a booking at the selected date and time. Please choose a different Groomer or Booking Date or time!'}, status=status.HTTP_400_BAD_REQUEST)
            
        # if TrainingBooking.objects.filter(pet=pet, booking_date_time=booking_date_time).exists():
        #     return Response({'error': f'The {trainer.fullName} already has a booking at the selected date and time.'}, status=status.HTTP_400_BAD_REQUEST)

        # Retrieve the price based on duration ID
        service_durations = service.serviceDuration
        duration_details = next((item for item in service_durations if item['id'] == int(duration_id)), None)

        if not duration_details:
            return Response({'error': 'Invalid duration ID.'}, status=status.HTTP_400_BAD_REQUEST)

        calculated_price = duration_details.get('price')

        # Prepare data for serializer
        data = {
            'trainer': trainer_id,
            'customer': customer_id,
            'pet': pet_id,
            'trainingServiceFacility': service_id,
            # 'booking_date_time': booking_date_time,
            'booking_start': booking_start,
            'booking_end': booking_end,
            'duration_id': duration_id,
            'price': calculated_price,
            'additionalInfo': additional_info,
        }
        # Serialize and save the data
        serializer = TrainingBookingSerializer(data=data, context={'user': user})

        if serializer.is_valid():
            training_booking = serializer.save()

            # Serialize related objects
            trainer_data = TrainerListSerializer(trainer).data
            customer_data = CustomerSerializer(customer).data
            pet_data = PetSerializer(pet).data
            serviceFacility_data = TrainingServiceFacilitySerializer(service).data

            response_data = {
                'trainingBooking': serializer.data,
                'trainerDetail': trainer_data,
                'customerDetail': customer_data,
                'petDetail': pet_data,
                'serviceFacilityDetail': serviceFacility_data,
            }
            return Response(response_data, status=status.HTTP_201_CREATED)

        # Handle serializer errors
        return Response({'errors': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


class UpdateTrainingBookingAPIView(APIView):
    permission_classes=[AllowAny]

    def post(self, request, *args, **kwargs):
        pk = request.query_params.get('pk')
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

        if not pk:
            return Response({"error": "Primary key (pk) is required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            booking = TrainingBooking.objects.get(pk=pk, user=user)
        except ObjectDoesNotExist:
            return Response({"error": "Booking not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = TrainingBookingSerializer(booking, data=request.data, partial=True, context={'user': user})

        try:
            if serializer.is_valid(raise_exception=True):
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
        except ValidationError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error": "An unexpected error occurred: " + str(e)},
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class DeleteTrainingBookingAPIView(APIView):
    permission_classes=[AllowAny]

    def post(self, request, *args, **kwargs):
        pk = request.query_params.get('pk')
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

        if not pk:
            return Response({"error": "Primary key (pk) is required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            booking = TrainingBooking.objects.get(pk=pk, user=user)
        except ObjectDoesNotExist:
            return Response({"error": "Booking not found."}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"error": "An unexpected error occurred: " + str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        try:
            booking.delete()
            return Response({"error": "Booking successfully deleted."}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": "Failed to delete booking: " + str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class FetchAllTrainingBookingsAPIView(APIView):
    permission_classes=[AllowAny]
    SERVICE_SLUG = 'training'

    def get_main_user_and_permissions(self, user_id):
        """
        Determines if the user_id belongs to a MainUser or Trainer (subuser).
        Returns (main_user, is_subuser, subuser_instance, permission_obj)
        """
        try:
            vet = Trainer.objects.get(id=user_id)
            main_user = vet.user
            role = vet.roles_permissions

            if role:
                perm = StaffRolesAndPermissions.objects.filter(
                    role=role
                ).first()
                return main_user, True, vet, perm
            return main_user, True, vet, None

        except Trainer.DoesNotExist:
            try:
                main_user = MainUser.objects.get(id=user_id)
                return main_user, False, None, None
            except MainUser.DoesNotExist:
                return None, False, None, None

    def attach_bookings_data(self, bookings_data, user):
        for booking in bookings_data:
            customer_id = booking.get('customer')
            pet_id = booking.get('pet')
            veterinarian_id = booking.get('trainer')
            service_id = booking.get('trainingServiceFacility')

            if customer_id:
                try:
                    customer = Customer.objects.get(pk=customer_id, user=user)
                    booking['customerDetail'] = CustomerSerializer(customer, context={'user': user}).data
                except Customer.DoesNotExist:
                    booking['customerDetail'] = 'Customer not found'

            if pet_id:
                try:
                    pet = Pet.objects.get(pk=pet_id, user=user)
                    data = PetSerializer(pet, context={'user': user}).data
                    booking['petDetail'] = data
                    booking['pets'] = data
                except Pet.DoesNotExist:
                    booking['petDetail'] = 'Pet not found'
                    booking['pets'] = None

            if veterinarian_id:
                try:
                    vet = Trainer.objects.get(pk=veterinarian_id, user=user)
                    booking['serviceProvider_detail'] = TrainerListSerializer(vet, context={'user': user}).data
                except Trainer.DoesNotExist:
                    booking['serviceProvider_detail'] = 'Trainer not found'

            if service_id:
                try:
                    service = TrainingServiceFacility.objects.get(pk=service_id, user=user)
                    booking['trainingServiceDetail'] = TrainingServiceFacilitySerializer(service, context={'user': user}).data
                except TrainingServiceFacility.DoesNotExist:
                    booking['trainingServiceDetail'] = 'Service not found'

            booking['trainingBookingId'] = booking.get('id')

    def post(self, request, *args, **kwargs):
        # user_id = request.data.get('userId')
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            user_id = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)
        if not user_id:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        page_size = int(request.data.get('page_size', -1))
        page = int(request.data.get('page', 1))

        main_user, is_subuser, subuser_instance, permission = self.get_main_user_and_permissions(user_id)

        if not main_user:
            return Response({'error': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)

        if is_subuser:
            if not permission or not permission.can_view:
                return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

            if permission.can_view_globally:
                bookings = TrainingBooking.objects.filter(user=main_user).order_by('-createdAt')
            else:
                bookings = TrainingBooking.objects.filter(user=main_user, trainer=subuser_instance).order_by('-createdAt')
        else:
            bookings = TrainingBooking.objects.filter(user=main_user).order_by('-createdAt')

        # Pagination logic
        if page_size == -1:
            serializer = TrainingBookingSerializer(bookings, many=True, context={'user': main_user})
            response_data = serializer.data
            self.attach_bookings_data(response_data, main_user)
            return Response({
                'bookings': response_data,
                'total_count': bookings.count(),
                'page': 1,
                'pages': 1
            })

        paginator = Paginator(bookings, page_size)
        try:
            paginated_bookings = paginator.page(page)
        except PageNotAnInteger:
            paginated_bookings = paginator.page(1)
        except EmptyPage:
            paginated_bookings = paginator.page(paginator.num_pages)

        serializer = TrainingBookingSerializer(paginated_bookings, many=True, context={'user': main_user})
        paginated_data = serializer.data
        self.attach_bookings_data(paginated_data, main_user)

        return Response({
            'bookings': paginated_data,
            'total_count': paginator.count,
            'page': page,
            'pages': paginator.num_pages
        }, status=status.HTTP_200_OK)


class SwitchTrainingBookingStatusAPIView(APIView):
    permission_classes=[AllowAny]
    def post(self, request):
        id = request.data.get('id')
        bookingStatus = request.data.get('status')
        paymentStatus = request.data.get('paymentStatus')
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
            training_booking = TrainingBooking.objects.get(pk=id, user=user)
        except TrainingBooking.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = TrainingBookingSerializer(training_booking, data=request.data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    
    # class FetchAllTrainingBookingsAPIView(APIView):
#     permission_classes = [AllowAny]

#     def post(self, request, *args, **kwargs):
#         page_size = int(request.data.get('page_size', -1))
#         page = int(request.data.get('page', 1))

#         mainUserId = request.query_params.get('userId')

#         if not mainUserId:
#             return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             user = MainUser.objects.get(id=mainUserId)
#         except MainUser.DoesNotExist:
#             return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

#         # Retrieve all bookings
#         bookings = TrainingBooking.objects.filter(user=user).order_by('-createdAt')
#         serializer = TrainingBookingSerializer(bookings, many=True, context={'user': user})
#         response_data = serializer.data

#         def attach_bookings_data(bookings_data):
#             # Enhance each booking with detailed information
#             for booking in bookings_data:
#                 booking_id = booking.get('id')
#                 customer_id = booking.get('customer')
#                 pet_id = booking.get('pet')
#                 trainer_id = booking.get('trainer')
#                 service_id = booking.get('trainingServiceFacility')  # Assume this is not a list

#                 # Retrieve and serialize related data
#                 if customer_id:
#                     try:
#                         customer = Customer.objects.get(pk=customer_id, user=user)
#                         customer_serializer = CustomerSerializer(customer, context={'user': user})
#                         booking['customerDetail'] = customer_serializer.data
#                     except Customer.DoesNotExist:
#                         booking['customerDetail'] = 'Customer not found'

#                 if pet_id:
#                     try:
#                         pet = Pet.objects.get(pk=pet_id, user=user)
#                         pet_serializer = PetSerializer(pet, context={'user': user})
#                         booking['petDetail'] = pet_serializer.data
#                         booking['pets'] = pet_serializer.data
#                     except Pet.DoesNotExist:
#                         booking['petDetail'] = 'Pet not found'
#                         booking['pets'] = None

#                 if trainer_id:
#                     try:
#                         trainer = Trainer.objects.get(pk=trainer_id, user=user)
#                         trainer_serializer = TrainerListSerializer(trainer, context={'user': user})
#                         booking['serviceProvider_detail'] = trainer_serializer.data
#                     except Trainer.DoesNotExist:
#                         booking['serviceProvider_detail'] = 'Trainer not found'

#                 # Handle service (assuming it's a single service)
#                 if service_id:
#                     try:
#                         service = TrainingServiceFacility.objects.get(pk=service_id, user=user)
#                         service_serializer = TrainingServiceFacilitySerializer(service, context={'user': user})
#                         booking['serviceFacilityDetail'] = service_serializer.data
#                     except TrainingServiceFacility.DoesNotExist:
#                         booking['serviceFacilityDetail'] = 'Service not found'

#                 if booking_id:
#                     booking['trainingBookingId'] = booking_id

#         # Applying filters
#         filters = Q()
#         if mainUserId:
#             filters &= Q(user_id=mainUserId)

#         if page_size == -1:
#             attach_bookings_data(response_data)
#             return Response({
#                 'bookings': response_data,
#                 'total_count': bookings.count(),
#                 'page': 1,
#                 'pages': 1
#             }, status=status.HTTP_200_OK)

#         paginator = Paginator(bookings, page_size)
#         total_count = paginator.count
#         try:
#             paginated_bookings = paginator.page(page)
#         except PageNotAnInteger:
#             paginated_bookings = paginator.page(1)
#         except EmptyPage:
#             paginated_bookings = paginator.page(paginator.num_pages)

#         paginated_bookings_serializer = TrainingBookingSerializer(paginated_bookings, many=True, context={'user': user})
#         paginated_bookings_data = paginated_bookings_serializer.data
#         attach_bookings_data(paginated_bookings_data)
#         return Response({
#             'bookings': paginated_bookings_data,
#             'total_count': total_count,
#             'page': page,
#             'pages': paginator.num_pages
#         }, status=status.HTTP_200_OK)