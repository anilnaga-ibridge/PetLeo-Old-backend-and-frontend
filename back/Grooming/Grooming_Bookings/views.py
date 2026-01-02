from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q
from datetime import datetime

from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from Grooming.models import (GroomingBooking, Categories, GroomingServiceList, Groomer)
from Customers.models import Customer, Pet
from ServiceProvider.models import MainUser
from .serializers import GroomingBookingSerializer
from Customers.serializers import CustomerSerializer
from Customers.pets.serializers import PetSerializer
from utils import send_sms, send_booking_confirmation_sms, check_overlapping_bookings
from Grooming.Groomer_list.serializers import GroomingCategoryListSerializer, GroomerListSerializer
from ..Service_list.serializers import GroomingServiceListSerializer
from SuperAdmin.models import StaffRolesAndPermissions
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed


class CreateGroomingBookingAPIView(APIView):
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
        groomer_id = full_data.get('groomerId')
        customer_id = full_data.get('customerId')
        pet_id = full_data.get('petId')
        service_id = full_data.get('groomingServiceFacility')
        # mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            groomer = Groomer.objects.get(id=groomer_id, user=user)
            customer = Customer.objects.get(pk=customer_id, user=user)
            pet = Pet.objects.get(pk=pet_id, user=user)
            # category = AllCategories.objects.get(pk=category_id)
            service = GroomingServiceList.objects.get(pk=service_id, user=user)
        except Groomer.DoesNotExist:
            return Response({'error': 'Groomer not found'}, status=status.HTTP_400_BAD_REQUEST)
        except Customer.DoesNotExist:
            return Response({'error': 'Customer not found'}, status=status.HTTP_400_BAD_REQUEST)
        except Pet.DoesNotExist:
            return Response({'error': 'Pet not found'}, status=status.HTTP_400_BAD_REQUEST)
        # except AllCategories.DoesNotExist:
        #     return Response({'error': 'Category not found'}, status=status.HTTP_400_BAD_REQUEST)
        except GroomingServiceList.DoesNotExist:
            return Response({'error': 'Service not found'}, status=status.HTTP_400_BAD_REQUEST)
        
        # booking_date = datetime.strptime(request.data.get('bookingDate'), '%Y-%m-%d')
        # booking_time = datetime.strptime(request.data.get('bookingTime'), '%H:%M').time()
        
        # if GroomingBooking.objects.filter(groomer=groomer, bookingDate=booking_date, bookingTime=booking_time).exists():
        #     return Response({'error': f'This {groomer.fullName} already has a booking at the selected date and time. Please choose a different Groomer or Booking Date or time!'}, status=status.HTTP_400_BAD_REQUEST)

        # if GroomingBooking.objects.filter(pet=pet, bookingDate=booking_date, bookingTime=booking_time).exists():
        #     return Response({'error': f'This {pet.petName} already has a booking at the selected date and time.'}, status=status.HTTP_400_BAD_REQUEST)
        
        booking_start = datetime.strptime(request.data.get('booking_start'), '%Y-%m-%d %H:%M')
        booking_end = datetime.strptime(request.data.get('booking_end'), '%Y-%m-%d %H:%M')
        
        if check_overlapping_bookings(user, booking_start, booking_end):
            return Response({"error": "There is already an overlapping booking for this service provider."}, status=400)
        
        if booking_end <= booking_start:
            return Response({'error': 'Drop-off date must be after pickup date.'}, status=status.HTTP_400_BAD_REQUEST)

        # Check for groomer conflicts
        conflicting_boarder_booking = GroomingBooking.objects.filter(
            groomer=groomer,
            status__in=['pending', 'confirmed', 'in_progress'],
            booking_start__lt=booking_end,
            booking_end__gt=booking_start
        ).exists()

        if conflicting_boarder_booking:
                return Response({'error': 'Boarder is not available for the selected date and time range.'},
                                status=status.HTTP_400_BAD_REQUEST)

        # Check for pet conflicts
        conflicting_pet_booking = GroomingBooking.objects.filter(
            pet=pet,
            status__in=['pending', 'confirmed', 'in_progress'],
            booking_start__lt=booking_end,
            booking_end__gt=booking_start
        ).exists()

        if conflicting_pet_booking:
            return Response({'error': f"{pet.petName or 'The pet'} already has a booking on the selected date."},
                            status=status.HTTP_400_BAD_REQUEST)

        # if GroomingBooking.objects.filter(groomer=groomer, booking_start=booking_start, booking_end=booking_end).exists():
        #     return Response({'error': f'This {groomer.fullName} already has a booking at the selected date and time. Please choose a different Groomer or Booking Date or time!'}, status=status.HTTP_400_BAD_REQUEST)

        # if GroomingBooking.objects.filter(pet=pet, booking_start=booking_start, booking_end=booking_end).exists():
        #     return Response({'error': f'This {pet.petName} already has a booking at the selected date and time.'}, status=status.HTTP_400_BAD_REQUEST)


        # Get the default price from the selected service
        default_price = service.defaultPrice

        # Prepare data for serializer
        data = {
            'groomer': groomer_id,
            'customer': customer_id,
            'pet': pet_id,
            # 'groomingCategory': category_id,
            'groomingServiceFacility': service_id,
            'bookingDate': full_data.get('bookingDate'),
            'bookingTime': full_data.get('bookingTime'),
            'booking_start': full_data.get('booking_start'),
            'booking_end': full_data.get('booking_end'),
            'additionalInfo': full_data.get('additionalInfo'),
            'price': default_price,
        }

        serializer = GroomingBookingSerializer(data=data, context={'user': user})

        if serializer.is_valid():
            grooming_booking = serializer.save()

            # Serialize the related model instances
            groomer_data = GroomerListSerializer(groomer).data
            customer_data = CustomerSerializer(customer).data
            pet_data = PetSerializer(pet).data
            # category_data = GroomingCategoryListSerializer(category).data
            serviceFacility_data = GroomingServiceListSerializer(service).data

            response_data = {
                'groomingBooking': serializer.data,
                'groomerDetail': groomer_data,
                'customerDetail': customer_data,
                'petDetail': pet_data,
                # 'category': category_data,
                'serviceFacilityDetail': serviceFacility_data
            }
            return Response(response_data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateGroomingBookingAPIView(APIView):
    permission_classes=[AllowAny]

    def post(self, request, pk, *args, **kwargs):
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
            booking = GroomingBooking.objects.get(pk=pk, user=user)
        except GroomingBooking.DoesNotExist:
            return Response({'error': 'Grooming booking Id not found.'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = GroomingBookingSerializer(booking, data=request.data, partial=True, context={'user': user})

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteGroomingBookingAPIView(APIView):
    permission_classes=[AllowAny]

    def post(self, request, *args, **kwargs):
        id = request.query_params.get('pk')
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

        booking = GroomingBooking.objects.get(pk=id, user=user)
        booking.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class FetchAllGroomingBookingsAPIView(APIView):
    permission_classes=[AllowAny]
    SERVICE_SLUG = 'grooming'

    def get_main_user_and_permissions(self, user_id):
        """
        Determines if the user_id belongs to a MainUser or Groomer (subuser).
        Returns (main_user, is_subuser, subuser_instance, permission_obj)
        """
        try:
            groomer = Groomer.objects.get(id=user_id)
            main_user = groomer.user
            role = groomer.roles_permissions

            if role:
                perm = StaffRolesAndPermissions.objects.filter(
                    role=role
                ).first()
                return main_user, True, groomer, perm
            return main_user, True, groomer, None

        except Groomer.DoesNotExist:
            try:
                main_user = MainUser.objects.get(id=user_id)
                return main_user, False, None, None
            except MainUser.DoesNotExist:
                return None, False, None, None

    def attach_bookings_data(self, bookings_data, user):
        for booking in bookings_data:
            customer_id = booking.get('customer')
            pet_id = booking.get('pet')
            groomer_id = booking.get('groomer')
            category_id = booking.get('groomingCategory')
            service_id = booking.get('groomingServiceFacility')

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

            if groomer_id:
                try:
                    groomer = Groomer.objects.get(pk=groomer_id, user=user)
                    booking['serviceProvider_detail'] = GroomerListSerializer(groomer, context={'user': user}).data
                except Groomer.DoesNotExist:
                    booking['serviceProvider_detail'] = 'Groomer not found'

            # if category_id:
            #     try:
            #         category = Categories.objects.get(pk=category_id, user=user)
            #         booking['groomingCategoryDetail'] = GroomingCategoryListSerializer(category, context={'user': user}).data
            #     except Categories.DoesNotExist:
            #         booking['groomingCategoryDetail'] = 'Category not found'

            if service_id:
                try:
                    service = GroomingServiceList.objects.get(pk=service_id, user=user)
                    booking['groomingServiceDetail'] = GroomingServiceListSerializer(service, context={'user': user}).data
                except GroomingServiceList.DoesNotExist:
                    booking['groomingServiceDetail'] = 'Service not found'

            booking['veterinaryBookingId'] = booking.get('id')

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
                bookings = GroomingBooking.objects.filter(user=main_user).order_by('-createdAt')
            else:
                bookings = GroomingBooking.objects.filter(user=main_user, groomer=subuser_instance).order_by('-createdAt')
        else:
            bookings = GroomingBooking.objects.filter(user=main_user).order_by('-createdAt')

        # Pagination logic
        if page_size == -1:
            serializer = GroomingBookingSerializer(bookings, many=True, context={'user': main_user})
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

        serializer = GroomingBookingSerializer(paginated_bookings, many=True, context={'user': main_user})
        paginated_data = serializer.data
        self.attach_bookings_data(paginated_data, main_user)

        return Response({
            'bookings': paginated_data,
            'total_count': paginator.count,
            'page': page,
            'pages': paginator.num_pages
        }, status=status.HTTP_200_OK)


class RetrieveGroomingBookingAPIView(APIView):
    permission_classes=[AllowAny]

    def post(self, request, pk, *args, **kwargs):
        mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
        booking = GroomingBooking.objects.get(pk=pk, user=user)
        serializer = GroomingBookingSerializer(booking, context={'user': user})
        return Response(serializer.data, status=status.HTTP_200_OK)


class SwitchGroomingBookingStatusAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        id = request.data.get('id')
        bookingStatus = request.data.get('status')
        paymentStatus = request.data.get('paymentStatus')
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            mainUserId = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)
        # mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            grooming_booking = GroomingBooking.objects.get(pk=id, user=user)
        except GroomingBooking.DoesNotExist:
            return Response({'error': 'Booking Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = GroomingBookingSerializer(grooming_booking, data=request.data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
