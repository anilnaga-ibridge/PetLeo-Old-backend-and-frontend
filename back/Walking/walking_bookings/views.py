from django.core.exceptions import ObjectDoesNotExist, ValidationError
from django.core.paginator import PageNotAnInteger, Paginator, EmptyPage
from django.db.models import Q
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from uuid import UUID
from datetime import datetime

from ServiceProvider.models import MainUser
from Walking.models import (Walker, WalkingBooking, WalkingDurationList, Customer, Pet)
from Customers.serializers import CustomerSerializer
from Customers.pets.serializers import PetSerializer
from utils import send_sms, send_booking_confirmation_sms, check_overlapping_bookings
from Walking.walking_bookings.serializers import (WalkingBookingSerializer, WalkerSerializer,
                                                  WalkingDurationListSerializer, PetSerializer,
                                                  CustomerSerializer)
from SuperAdmin.models import StaffRolesAndPermissions
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed


class CreateWalkingBookingAPIView(APIView):
    permission_classes=[AllowAny]

    def post(self, request, *args, **kwargs):
        full_data = request.data

        walker_id = full_data.get('walkerId')
        customer_id = full_data.get('customerId')
        pet_id = full_data.get('petId')
        duration_id = full_data.get('durationId')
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
            UUID(walker_id)
            UUID(customer_id)
            UUID(pet_id)
        except ValueError:
            return Response({"error": "One or more IDs are not valid UUIDs."}, status=status.HTTP_400_BAD_REQUEST)
        # Validate the foreign key IDs
        try:
            walker = Walker.objects.get(id=walker_id, user=user)
            customer = Customer.objects.get(pk=customer_id, user=user)
            pet = Pet.objects.get(pk=pet_id, user=user)
            duration = WalkingDurationList.objects.get(pk=duration_id, user=user)
        except Walker.DoesNotExist:
            return Response({'error': 'Walker not found'}, status=status.HTTP_400_BAD_REQUEST)
        except Customer.DoesNotExist:
            return Response({'error': 'Customer not found'}, status=status.HTTP_400_BAD_REQUEST)
        except Pet.DoesNotExist:
            return Response({'error': 'Pet not found'}, status=status.HTTP_400_BAD_REQUEST)
        except WalkingDurationList.DoesNotExist:
            return Response({'error': 'Duration not found'}, status=status.HTTP_400_BAD_REQUEST)
        
        booking_start = datetime.strptime(request.data.get('booking_start'), '%Y-%m-%d %H:%M')
        booking_end = datetime.strptime(request.data.get('booking_end'), '%Y-%m-%d %H:%M')
        
        if check_overlapping_bookings(user, booking_start, booking_end):
            return Response({"error": "There is already an overlapping booking for this service provider."}, status=400)
        
        if booking_end <= booking_start:
                return Response({'error': 'Drop-off date must be after pickup date.'}, status=status.HTTP_400_BAD_REQUEST)

        # Check for boarder conflicts
        conflicting_boarder_booking = WalkingBooking.objects.filter(
            walker=walker,
            status__in=['pending', 'confirmed', 'in_progress'],
            booking_start__lt=booking_end,
            booking_end__gt=booking_start
        ).exists()

        if conflicting_boarder_booking:
            return Response({'error': 'Boarder is not available for the selected date and time range.'},
                            status=status.HTTP_400_BAD_REQUEST)

        # Check for pet conflicts
        conflicting_pet_booking = WalkingBooking.objects.filter(
            pet=pet,
            status__in=['pending', 'confirmed', 'in_progress'],
            booking_start__lt=booking_end,
            booking_end__gt=booking_start
        ).exists()

        if conflicting_pet_booking:
            return Response({'error': f"{pet.petName or 'The pet'} already has a booking on the selected date."},
                            status=status.HTTP_400_BAD_REQUEST)

        # Service Based price for booking
        default_price = duration.price

        # Prepare data for serializer
        data = {
            'walker': walker_id,
            'customer': customer_id,
            'pet': pet_id,
            'duration': duration_id,
            # 'booking_date_time': full_data.get('booking_date_time'),
            'booking_start': full_data.get('booking_start'),
            'booking_end': full_data.get('booking_end'),
            'price': default_price,
            'additionalInfo': full_data.get('additionalInfo'),
            'dropAndPickupAddress': full_data.get('dropAndPickupAddress'),
        }

        serializer = WalkingBookingSerializer(data=data, context={'user': user})

        if serializer.is_valid():
            walking_booking = serializer.save()

            # Serialize the related model instances
            walker_data = WalkerSerializer(walker, context={'user': user}).data
            customer_data = CustomerSerializer(customer, context={'user': user}).data
            pet_data = PetSerializer(pet, context={'user': user}).data
            duration_data = WalkingDurationListSerializer(duration, context={'user': user}).data

            response_data = {
                'walkingBooking': serializer.data,
                'walkerDetail': walker_data,
                'customerDetail': customer_data,
                'petDetail': pet_data,
                'durationDetail': duration_data
            }
            return Response(response_data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateWalkingBookingAPIView(APIView):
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
            booking = WalkingBooking.objects.get(pk=pk, user=user)
        except ObjectDoesNotExist:
            return Response({"error": "Booking not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = WalkingBookingSerializer(booking, data=request.data, partial=True, context={'user': user})

        try:
            if serializer.is_valid(raise_exception=True):
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
        except ValidationError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error": "An unexpected error occurred: " + str(e)},
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class DeleteWalkingBookingAPIView(APIView):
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
            booking = WalkingBooking.objects.get(pk=pk, user=user)
        except ObjectDoesNotExist:
            return Response({"error": "Booking not found."}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"error": "An unexpected error occurred: " + str(e)},
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        try:
            booking.delete()
            return Response({"error": "Booking successfully deleted."}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": "Failed to delete booking: " + str(e)},
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class FetchAllWalkingBookingsAPIView(APIView):
    permission_classes=[AllowAny]
    SERVICE_SLUG = 'walking'

    def get_main_user_and_permissions(self, user_id):
        """
        Determines if the user_id belongs to a MainUser or Walker (subuser).
        Returns (main_user, is_subuser, subuser_instance, permission_obj)
        """
        try:
            vet = Walker.objects.get(id=user_id)
            main_user = vet.user
            role = vet.roles_permissions

            if role:
                perm = StaffRolesAndPermissions.objects.filter(
                    role=role
                ).first()
                return main_user, True, vet, perm
            return main_user, True, vet, None

        except Walker.DoesNotExist:
            try:
                main_user = MainUser.objects.get(id=user_id)
                return main_user, False, None, None
            except MainUser.DoesNotExist:
                return None, False, None, None

    def attach_bookings_data(self, bookings_data, user):
        for booking in bookings_data:
            customer_id = booking.get('customer')
            pet_id = booking.get('pet')
            walker_id = booking.get('walker')
            duration_id = booking.get('duration')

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

            if walker_id:
                try:
                    vet = Walker.objects.get(pk=walker_id, user=user)
                    booking['serviceProvider_detail'] = WalkerSerializer(vet, context={'user': user}).data
                except Walker.DoesNotExist:
                    booking['serviceProvider_detail'] = 'Walker not found'

            if duration_id:
                try:
                    duration = WalkingDurationList.objects.get(pk=duration_id, user=user)
                    booking['durationDetail'] = WalkingDurationListSerializer(duration, context={'user': user}).data
                except WalkingDurationListSerializer.DoesNotExist:
                    booking['durationDetail'] = 'Category not found'

            booking['walkingBookingId'] = booking.get('id')

    def post(self, request, *args, **kwargs):
        # user_id = request.data.get('userId')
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

        page_size = int(request.data.get('page_size', -1))
        page = int(request.data.get('page', 1))

        main_user, is_subuser, subuser_instance, permission = self.get_main_user_and_permissions(mainUserId)

        if not main_user:
            return Response({'error': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)

        if is_subuser:
            if not permission or not permission.can_view:
                return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

            if permission.can_view_globally:
                bookings = WalkingBooking.objects.filter(user=main_user).order_by('-createdAt')
            else:
                bookings = WalkingBooking.objects.filter(user=main_user, walker=subuser_instance).order_by('-createdAt')
        else:
            bookings = WalkingBooking.objects.filter(user=main_user).order_by('-createdAt')

        # Pagination logic
        if page_size == -1:
            serializer = WalkingBookingSerializer(bookings, many=True, context={'user': main_user})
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

        serializer = WalkingBookingSerializer(paginated_bookings, many=True, context={'user': main_user})
        paginated_data = serializer.data
        self.attach_bookings_data(paginated_data, main_user)

        return Response({
            'bookings': paginated_data,
            'total_count': paginator.count,
            'page': page,
            'pages': paginator.num_pages
        }, status=status.HTTP_200_OK)


#1
# class FetchAllWalkingBookingsAPIView(APIView):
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
#         bookings = WalkingBooking.objects.filter(user=user).order_by('-createdAt')
#         serializer = WalkingBookingSerializer(bookings, many=True, context={'user': user})
#         response_data = serializer.data

#         filters = Q()
#         if mainUserId:
#             filters &= Q(user_id=mainUserId)

#         def attach_bookings_data(bookings_data):
#             # Enhance each booking with detailed information
#             for booking in bookings_data:
#                 booking_id = booking.get('id')
#                 customer_id = booking.get('customer')
#                 pet_id = booking.get('pet')
#                 walker_id = booking.get('walker')
#                 duration_id = booking.get('duration')  # Assume this is not a list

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

#                 if walker_id:
#                     try:
#                         walker = Walker.objects.get(pk=walker_id, user=user)
#                         trainer_serializer = WalkerSerializer(walker, context={'user': user})
#                         booking['serviceProvider_detail'] = trainer_serializer.data
#                     except Walker.DoesNotExist:
#                         booking['serviceProvider_detail'] = 'Walker not found'

#                 # Handle duration (assuming it's a single duration)
#                 if duration_id:
#                     try:
#                         duration = WalkingDurationList.objects.get(pk=duration_id, user=user)
#                         service_serializer = WalkingDurationListSerializer(duration, context={'user': user})
#                         booking['durationDetail'] = service_serializer.data
#                     except WalkingDurationList.DoesNotExist:
#                         booking['durationDetail'] = 'Service not found'

#                 if booking_id:
#                     booking['trainingBookingId'] = booking_id

#         if page_size == -1:
#             attach_bookings_data(response_data)
#             return Response({
#                 'bookings': response_data,
#                 'total_count': bookings.count(),
#                 'page': 1,
#                 'page_size': 1,
#             }, status=status.HTTP_200_OK)

#         paginator = Paginator(bookings, page_size)
#         total_count = paginator.count
#         try:
#             paginated_bookings = paginator.page(page)
#         except PageNotAnInteger:
#             paginated_bookings = paginator.page(1)
#         except EmptyPage:
#             paginated_bookings = paginator.page(paginator.num_pages)

#         paginated_bookings_serializer = WalkingBookingSerializer(paginated_bookings, many=True, context={'user': user})
#         paginated_bookings_data = paginated_bookings_serializer.data
#         attach_bookings_data(paginated_bookings_data)

#         return Response({
#             'bookings': paginated_bookings_data,
#             'total_count': total_count,
#             'page': page,
#             'page_size': paginator.num_pages
#         }, status=status.HTTP_200_OK)


class SwitchWalkingBookingStatusAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        id = request.data.get('id')
        bookingStatus = request.data.get('status')
        paymentStatus = request.data.get('paymentStatus')
        mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
        try:
            walkingBooking = WalkingBooking.objects.get(pk=id, user=user)
        except WalkingBooking.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = WalkingBookingSerializer(walkingBooking, data=request.data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
