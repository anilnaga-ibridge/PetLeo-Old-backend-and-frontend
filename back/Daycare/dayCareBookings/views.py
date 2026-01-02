from datetime import datetime

from django.core.exceptions import ObjectDoesNotExist, ValidationError
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from uuid import UUID

from Daycare.models import (DaycareTaker, DayCareBookings, Customer, Pet)
from Customers.serializers import CustomerSerializer
from Customers.pets.serializers import PetSerializer
from ServiceProvider.models import MainUser
from utils import send_sms, send_booking_confirmation_sms, check_overlapping_bookings
from Daycare.dayCareBookings.serializers import (DayCareBookingsSerializer, DaycareTakerSerializer,
                                                 PetSerializer, CustomerSerializer)

from SuperAdmin.models import StaffRolesAndPermissions
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed


class CreateDayCareBookingsAPIView(APIView):
    permission_classes=[AllowAny]

    def post(self, request, *args, **kwargs):
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            mainUserId = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)
        
        full_data = request.data
        daycareTaker_id = full_data.get('daycareTakerId')
        customer_id = full_data.get('customerId')
        pet_id = full_data.get('petId')
        # mainUserId = request.query_params.get('userId')


        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotexist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            UUID(daycareTaker_id)
            UUID(customer_id)
            UUID(pet_id)
        except ValueError:
            return Response({'erro': 'One or more IDs are not valid UUIDs.'}, status=status.HTTP_400_BAD_REQUEST)
        # Validate the foreign key IDs
        try:
            daycareTaker = DaycareTaker.objects.get(id=daycareTaker_id, user=user)
            customer = Customer.objects.get(pk=customer_id, user=user)
            pet = Pet.objects.get(pk=pet_id, user=user)
        except DaycareTaker.DoesNotExist:
            return Response({'error': 'DaycareTaker not found'}, status=status.HTTP_400_BAD_REQUEST)
        except Customer.DoesNotExist:
            return Response({'error': 'Customer not found'}, status=status.HTTP_400_BAD_REQUEST)
        except Pet.DoesNotExist:
            return Response({'error': 'Pet not found'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Retrieve the oneDayPrice (ForeignKey) from daycareTaker
            booking_configuration = daycareTaker.oneDayPrice  # Related BookingConfiguration instance
            if not booking_configuration:
                return Response({'error': 'Boarder does not have a valid pricing configuration.'},
                                status=status.HTTP_400_BAD_REQUEST)

            pet_daycare_amount_per_day = booking_configuration.petDaycareAmountPerDay
            
            booking_start = datetime.strptime(request.data.get('booking_start'), '%Y-%m-%d %H:%M')
            booking_end = datetime.strptime(request.data.get('booking_end'), '%Y-%m-%d %H:%M')
            
            if check_overlapping_bookings(user, booking_start, booking_end):
                return Response({"error": "There is already an overlapping booking for this service provider."}, status=400)

            if booking_end <= booking_start:
                return Response({'error': 'Drop-off date must be after pickup date.'}, status=status.HTTP_400_BAD_REQUEST)

            # Check for daycareTaker conflicts
            conflicting_boarder_booking = DayCareBookings.objects.filter(
                daycareTaker=daycareTaker,
                status__in=['pending', 'confirmed', 'in_progress'],
                booking_start__lt=booking_end,
                booking_end__gt=booking_start
            ).exists()

            if conflicting_boarder_booking:
                return Response({'error': 'Boarder is not available for the selected date and time range.'},
                                status=status.HTTP_400_BAD_REQUEST)

            # Check for pet conflicts
            conflicting_pet_booking = DayCareBookings.objects.filter(
                pet=pet,
                status__in=['pending', 'confirmed', 'in_progress'],
                booking_start__lt=booking_end,
                booking_end__gt=booking_start
            ).exists()

            if conflicting_pet_booking:
                return Response({'error': f"{pet.petName or 'The pet'} already has a DayCareBookings on the selected date."},
                                status=status.HTTP_400_BAD_REQUEST)

            # Calculate price
            days = (booking_end - booking_start).days
            total_price = days * pet_daycare_amount_per_day

            # Prepare data for serializer
            total_price = days * pet_daycare_amount_per_day
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        # Prepare data for serializer
        data = {
            'daycareTaker': daycareTaker_id,
            'customer': customer_id,
            'pet': pet_id,
            'user': mainUserId,
            'booking_start': full_data.get('booking_start'),
            'booking_end': full_data.get('booking_end'),
            'favouriteFood': full_data.get('favouriteFood'),
            'favouriteActivity': full_data.get('favouriteActivity'),
            'status': full_data.get('status'),
            'paymentStatus': full_data.get('paymentStatus'),
            'totalAmount': full_data.get('additionalInfo'),
            'dropAndPickupAddress': full_data.get('dropAndPickupAddress'),
            'additionalInfo': full_data.get('additionalInfo'),
            'price': total_price
        }

        serializer = DayCareBookingsSerializer(data=data, context={'user': user})
        if serializer.is_valid():
            daycare_booking = serializer.save()

            # Serialize the related model instances
            daycareTaker_data = DaycareTakerSerializer(daycareTaker).data
            customer_data = CustomerSerializer(customer).data
            pet_data = PetSerializer(pet).data

            response_data = {
                'daycareBookingDetail': serializer.data,
                'daycareTakerDetail': daycareTaker_data,
                'customerDetail': customer_data,
                'petDetail': pet_data,
            }
            return Response(response_data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateDayCareBookingsAPIView(APIView):
    permission_classes=[AllowAny]

    def post(self, request, *args, **kwargs):
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            mainUserId = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)
        
        pk = request.query_params.get('pk')
        # mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotexist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
        if not pk:
            return Response({"error": "Primary key (pk) is required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            booking = DayCareBookings.objects.get(pk=pk, user=user)
        except ObjectDoesNotExist:
            return Response({"error": "DayCareBookings not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = DayCareBookingsSerializer(booking, data=request.data, partial=True, context={'user': user})

        try:
            if serializer.is_valid(raise_exception=True):
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
        except ValidationError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error": "An unexpected error occurred: " + str(e)},
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class DeleteDayCareBookingsAPIView(APIView):
    permission_classes=[AllowAny]

    def post(self, request, *args, **kwargs):
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            mainUserId = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)
        
        pk = request.query_params.get('pk')
        # mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotexist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
        if not pk:
            return Response({"error": "Primary key (pk) is required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            booking = DayCareBookings.objects.get(pk=pk, user=user)
        except ObjectDoesNotExist:
            return Response({"error": "DayCareBookings not found."}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"error": "An unexpected error occurred: " + str(e)},
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        try:
            booking.delete()
            return Response({"error": "DayCareBookings successfully deleted."}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": "Failed to delete booking: " + str(e)},
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class FetchAllDayCareBookingsAPIView(APIView):
    permission_classes=[AllowAny]
    SERVICE_SLUG = 'daycare'

    def get_main_user_and_permissions(self, user_id):
        """
        Determines if the user_id belongs to a MainUser or DaycareTaker (subuser).
        Returns (main_user, is_subuser, subuser_instance, permission_obj)
        """
        try:
            daycareTaker = DaycareTaker.objects.get(id=user_id)
            main_user = daycareTaker.user
            role = daycareTaker.roles_permissions

            if role:
                perm = StaffRolesAndPermissions.objects.filter(
                    role=role
                ).first()
                return main_user, True, daycareTaker, perm
            return main_user, True, daycareTaker, None

        except DaycareTaker.DoesNotExist:
            try:
                main_user = MainUser.objects.get(id=user_id)
                return main_user, False, None, None
            except MainUser.DoesNotExist:
                return None, False, None, None

    def attach_bookings_data(self, bookings_data, user):
        for booking in bookings_data:
            customer_id = booking.get('customer')
            pet_id = booking.get('pet')
            daycareTaker_id = booking.get('daycareTaker')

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

            if daycareTaker_id:
                try:
                    daycareTaker = DaycareTaker.objects.get(pk=daycareTaker_id, user=user)
                    booking['serviceProvider_detail'] = DaycareTakerSerializer(daycareTaker, context={'user': user}).data
                except DaycareTaker.DoesNotExist:
                    booking['serviceProvider_detail'] = 'DaycareTaker not found'

            booking['daycareBookingId'] = booking.get('id')

    def post(self, request, *args, **kwargs):
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            user_id = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)
        # user_id = request.data.get('userId')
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
                bookings = DayCareBookings.objects.filter(user=main_user).order_by('-createdAt')
            else:
                bookings = DayCareBookings.objects.filter(user=main_user, daycareTaker=subuser_instance).order_by('-createdAt')
        else:
            bookings = DayCareBookings.objects.filter(user=main_user).order_by('-createdAt')

        # Pagination logic
        if page_size == -1:
            serializer = DayCareBookingsSerializer(bookings, many=True, context={'user': main_user})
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

        serializer = DayCareBookingsSerializer(paginated_bookings, many=True, context={'user': main_user})
        paginated_data = serializer.data
        self.attach_bookings_data(paginated_data, main_user)

        return Response({
            'bookings': paginated_data,
            'total_count': paginator.count,
            'page': page,
            'pages': paginator.num_pages
        }, status=status.HTTP_200_OK)


class SwitchDayCareBookingsStatusAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            mainUserId = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)
        
        id = request.data.get('id')
        bookingStatus = request.data.get('status')
        paymentStatus = request.data.get('paymentStatus')
        # mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotexist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            walkingBooking = DayCareBookings.objects.get(pk=id, user=user)
        except DayCareBookings.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = DayCareBookingsSerializer(walkingBooking, data=request.data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
