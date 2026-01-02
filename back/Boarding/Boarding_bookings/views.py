from datetime import datetime

from django.db.models import Q
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger

from Boarding.models import Boarder, Booking, Customer, Pet, ServiceFacility
from Boarding.Boarding_bookings.serializers import BoardingBookingSerializer
from Boarding.Boarder_list.serializers import BoarderListSerializer
from Boarding.Service_facility.serializers import ServiceFacilitySerializer
from Customers.serializers import CustomerSerializer
from Customers.pets.serializers import PetSerializer
from ServiceProvider.models import MainUser
from utils import send_booking_confirmation_sms, has_conflicting_booking, check_overlapping_bookings
from SuperAdmin.models import StaffRolesAndPermissions
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed


class CreateBoardingBookingAPIView(APIView):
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
        
        # mainUserId = request.query_params.get('userId')
        boarder_id = request.data.get('boarderId')
        customer_id = request.data.get('customerId')
        pet_id = request.data.get('petId')
        additional_facility_ids = request.data.get('facilityIds', [])

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotexist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        # Validate the foreign key IDs
        try:
            boarder = Boarder.objects.get(pk=boarder_id, user=user)
            customer = Customer.objects.get(pk=customer_id, user=user)
            pet = Pet.objects.get(pk=pet_id, user=user)
        except Boarder.DoesNotExist:
            return Response({'error': 'Boarder not found'}, status=status.HTTP_400_BAD_REQUEST)
        except Customer.DoesNotExist:
            return Response({'error': 'Customer not found'}, status=status.HTTP_400_BAD_REQUEST)
        except Pet.DoesNotExist:
            return Response({'error': 'Pet not found'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            booking_configuration = boarder.oneDayPrice
            if not booking_configuration:
                return Response({'error': 'Boarder does not have a valid pricing configuration.'},
                                status=status.HTTP_400_BAD_REQUEST)
            pet_boarding_amount_per_day = booking_configuration.petBoardingAmountPerDay
            
            booking_start = datetime.strptime(request.data.get('booking_start'), '%Y-%m-%d %H:%M')
            booking_end = datetime.strptime(request.data.get('booking_end'), '%Y-%m-%d %H:%M')
            
            # if has_conflicting_booking(user, booking_start, booking_end, exclude_booking_id=None):
            #     return Response({"error": "There is already an overlapping booking for this service provider."}, status=400)
            
            if check_overlapping_bookings(user, booking_start, booking_end):
                return Response({"error": "There is already an overlapping booking for this service provider."}, status=400)


            if booking_end <= booking_start:
                return Response({'error': 'Drop-off date must be after pickup date.'}, status=status.HTTP_400_BAD_REQUEST)

            # Check for boarder conflicts
            conflicting_boarder_booking = Booking.objects.filter(
                boarder=boarder,
                status__in=['pending', 'confirmed', 'in_progress'],
                booking_start__lt=booking_end,
                booking_end__gt=booking_start
            ).exists()

            if conflicting_boarder_booking:
                return Response({'error': 'Boarder is not available for the selected date and time range.'},
                                status=status.HTTP_400_BAD_REQUEST)

            # Check for pet conflicts
            conflicting_pet_booking = Booking.objects.filter(
                pet=pet,
                status__in=['pending', 'confirmed', 'in_progress'],
                booking_start__lt=booking_end,
                booking_end__gt=booking_start
            ).exists()

            if conflicting_pet_booking:
                return Response({'error': f"{pet.petName or 'The pet'} already has a booking on the selected date."},
                                status=status.HTTP_400_BAD_REQUEST)

            # Calculate price
            days = (booking_end - booking_start).days
            total_price = days * pet_boarding_amount_per_day

            # Prepare data for serializer
            data = {
                'user': str(user.id),
                'boarder': boarder_id,
                'customer': customer_id,
                'pet': pet_id,
                # 'dropOffDate': request.data.get('dropOffDate'),
                # 'dropOffTime': request.data.get('dropOffTime'),
                # 'pickupDate': request.data.get('pickUpDate'),
                # 'pickupTime': request.data.get('pickUpTime'),
                'booking_start': booking_start,
                'booking_end': booking_end,
                'dropAndPickupAddresses': request.data.get('dropOffAndPickUpAddress'),
                'additionalInfo': request.data.get('additionalInfo'),
                'status': request.data.get('status'),
                'paymentStatus': request.data.get('paymentStatus'),
                'price': total_price,
                'additionalFacility': request.data.get('facilityIds', [])
            }

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        serializer = BoardingBookingSerializer(data=data, context={'user': user})
        if serializer.is_valid():
            boarding_booking = serializer.save()

            # Add the additional facilities to the instance
            for facility_id in additional_facility_ids:
                try:
                    facility = ServiceFacility.objects.get(pk=facility_id)
                    boarding_booking.additionalFacility.add(facility)
                except Booking.DoesNotExist:
                    return Response({'error': f'Service Facility with id {facility_id} not found.'},
                                    status=status.HTTP_400_BAD_REQUEST)

            boarding_booking.save()

            # Serialize the related model instances
            boarder_data = BoarderListSerializer(boarder).data
            customer_data = CustomerSerializer(customer).data
            pet_data = PetSerializer(pet).data
            additional_facility_data = [
                ServiceFacilitySerializer(ServiceFacility.objects.get(pk=facility_id)).data
                for facility_id in additional_facility_ids]

            # Prepare the SMS messages
            # customer_message = (
            #     f"Booking Confirmation:\nBoarder: {boarder_data['fullName']}\nPhone: {boarder_data['']}\nEmail: {boarder_data['email']}\n"
            #     f"Drop-off Date: {boarding_booking.dropOffDate}\nDrop-off Time: {boarding_booking.dropOffTime}\n"
            #     f"Pickup Date: {boarding_booking.pickupDate}\nPickup Time: {boarding_booking.pickupTime}\n"
            #     f"Address: {boarding_booking.dropAndPickupAddresses}\nPet: {pet_data['petName']}\nStatus: {boarding_booking.status}\n"
            #     f"Price: {boarding_booking.price}")
            #
            # boarder_message = (f"New Booking:\nCustomer: {customer_data['fullName']}\nPhone: {customer_data['contact']}\n"
            #                    f"Pet: {pet_data['petName']}\nDrop-off Date: {boarding_booking.dropOffDate}\nDrop-off Time: {boarding_booking.dropOffTime}\n"
            #                    f"Pickup Date: {boarding_booking.pickupDate}\nPickup Time: {boarding_booking.pickupTime}\n"
            #                    f"Address: {boarding_booking.dropAndPickupAddresses}")
            #
            # # Send SMS to customer
            # send_sms(customer_data['contact'], customer_message)
            #
            # # Send SMS to boarder
            # send_sms(boarder_data['contact'], boarder_message)

            # customer_message = (
            #     f"Booking Confirmation: "
            #     f"Boarder: {boarder_data['fullName']} "
            #     f"Email: {boarder_data['email']} "
            #     f"Drop-off Date: {boarding_booking.dropOffDate} "
            #     f"Drop-off Time: {boarding_booking.dropOffTime} "
            #     f"Pickup Date: {boarding_booking.pickupDate} "
            #     f"Pickup Time: {boarding_booking.pickupTime} "
            #     f"Address: {boarding_booking.dropAndPickupAddresses} "
            #     f"Pet: {pet_data['petName']} "
            #     f"Status: {boarding_booking.status} "
            #     f"Price: {boarding_booking.price} INR"
            # )
            #
            # boarder_message = (
            #     f"New Booking: "
            #     f"Customer: {customer_data['fullName']} "
            #     f"Phone: {customer_data['contact']} "
            #     f"Pet: {pet_data['petName']} "
            #     f"Drop-off Date: {boarding_booking.dropOffDate} "
            #     f"Drop-off Time: {boarding_booking.dropOffTime} "
            #     f"Pickup Date: {boarding_booking.pickupDate} "
            #     f"Pickup Time: {boarding_booking.pickupTime} "
            #     f"Address: {boarding_booking.dropAndPickupAddresses}"
            # )

            # Send SMS to customer
            # send_booking_confirmation_sms(customer_data['contact'], boarder_data['fullName'],
            #                               boarder_data['email'],
            #                               boarding_booking.dropOffDate, boarding_booking.dropOffTime,
            #                               boarding_booking.pickupDate, boarding_booking.pickupTime,
            #                               boarding_booking.dropAndPickupAddresses, pet_data['petName'],
            #                               boarding_booking.status, boarding_booking.price)

            # Send SMS to boarder
            # send_booking_confirmation_sms(boarder_data['contact'], customer_data['fullName'],
            #                               customer_data['email'],
            #                               boarding_booking.dropOffDate, boarding_booking.dropOffTime,
            #                               boarding_booking.pickupDate, boarding_booking.pickupTime,
            #                               boarding_booking.dropAndPickupAddresses, pet_data['petName'],
            #                               boarding_booking.status, boarding_booking.price)

            response_data = {
                'boardingBooking': serializer.data,
                'boarder': boarder_data,
                'customer': customer_data,
                'pet': pet_data,
                'additionalFacility': additional_facility_data,
                'service': 'Boarding',
            }
            return Response(response_data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateBoardingBookingAPIView(APIView):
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
        # mainUserId = request.query_params.get('userId')
        bookingId = request.query_params.get('bookingId')
        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotexist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        booking = Booking.objects.get(pk=bookingId, user=user)
        serializer = BoardingBookingSerializer(booking, data=request.data, partial=True, context={'user': user})

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteBoardingBookingAPIView(APIView):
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
        # mainUserId = request.query_params.get('userId')
        bookingId = request.query_params.get('bookingId')
        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotexist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        booking = Booking.objects.get(pk=bookingId, user=user)
        booking.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class FetchAllBoardingBookingsAPIView(APIView):
    permission_classes=[AllowAny]
    SERVICE_SLUG = 'boarding'

    def get_main_user_and_permissions(self, user_id):
        """
        Determines if the user_id belongs to a MainUser or Boarder (subuser).
        Returns (main_user, is_subuser, subuser_instance, permission_obj)
        """
        try:
            boarder = Boarder.objects.get(id=user_id)
            main_user = boarder.user
            role = boarder.roles_permissions

            if role:
                perm = StaffRolesAndPermissions.objects.filter(
                    role=role
                ).first()
                return main_user, True, boarder, perm
            return main_user, True, boarder, None

        except Boarder.DoesNotExist:
            try:
                main_user = MainUser.objects.get(id=user_id)
                return main_user, False, None, None
            except MainUser.DoesNotExist:
                return None, False, None, None

    def attach_bookings_data(self, bookings_data, user):
        for booking in bookings_data:
            customer_id = booking.get('customer')
            pet_id = booking.get('pet')
            boarder_id = booking.get('boarder')
            category_id = booking.get('vetCategory')
            service_id = booking.get('vetServiceFacility')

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

            if boarder_id:
                try:
                    vet = Boarder.objects.get(pk=boarder_id, user=user)
                    booking['serviceProvider_detail'] = BoarderListSerializer(vet, context={'user': user}).data
                except Boarder.DoesNotExist:
                    booking['serviceProvider_detail'] = 'Boarder not found'

            if service_id:
                try:
                    service = ServiceFacility.objects.get(pk=service_id, user=user)
                    booking['boardingServiceDetail'] = ServiceFacilitySerializer(service, context={'user': user}).data
                except ServiceFacility.DoesNotExist:
                    booking['boardingServiceDetail'] = 'Service not found'

            booking['boardingBookingId'] = booking.get('id')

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
                bookings = Booking.objects.filter(user=main_user).order_by('-createdAt')
            else:
                bookings = Booking.objects.filter(user=main_user, boarder=subuser_instance).order_by('-createdAt')
        else:
            bookings = Booking.objects.filter(user=main_user).order_by('-createdAt')

        # Pagination logic
        if page_size == -1:
            serializer = BoardingBookingSerializer(bookings, many=True, context={'user': main_user})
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

        serializer = BoardingBookingSerializer(paginated_bookings, many=True, context={'user': main_user})
        paginated_data = serializer.data
        self.attach_bookings_data(paginated_data, main_user)

        return Response({
            'bookings': paginated_data,
            'total_count': paginator.count,
            'page': page,
            'pages': paginator.num_pages
        }, status=status.HTTP_200_OK)


class RetrieveBoardingBookingAPIView(APIView):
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
        # mainUserId = request.body.get('userId')
        bookingId = request.body.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotexist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        booking = Booking.objects.get(pk=bookingId, user=user)
        serializer = BoardingBookingSerializer(booking)
        return Response(serializer.data, status=status.HTTP_200_OK)


class SwitchBoardingBookingStatusAPIView(APIView):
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
        # mainUserId = request.query_params.get('userId')
        bookingId = request.data.get('bookingId')
        bookingStatus = request.data.get('status')
        paymentStatus = request.data.get('paymentStatus')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotexist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            boarding_booking = Booking.objects.get(pk=bookingId, user=user)
        except Booking.DoesNotExist:
            return Response({'error': 'Booking ID Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = BoardingBookingSerializer(boarding_booking, data=request.data, partial=True,
                                               context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)