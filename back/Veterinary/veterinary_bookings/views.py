import json
from datetime import datetime
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from ServiceProvider.models import MainUser
from Veterinary.category.serializers import VetCategorySerializer
from Veterinary.models import VeterinaryBooking, NewVetServiceList, Veterinarian, VetCategories
from Customers.models import Customer, Pet
from Veterinary.veterinary_bookings.serializers import (VeterinaryBookingSerializer, AllCategoriesSerializer,
                                                        NewVetServiceListSerializer)
from Customers.serializers import CustomerSerializer
from Customers.pets.serializers import PetSerializer
from Veterinary.veterinarian_list.serializers import VeterinarianListSerializer
from utils import check_overlapping_bookings
from SuperAdmin.models import StaffRolesAndPermissions
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed


class CreateVeterinaryBookingAPIView(APIView):
    permission_classes=[AllowAny]

    def post(self, request, *args, **kwargs):
        booking_form_json = request.data.get('bookingForm')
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

        # Check if booking_form_json is not None
        if not booking_form_json:
            return Response(
                {"error": "Invalid input: booking_form_json is missing or empty."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # Attempt to parse the JSON string
            full_data = json.loads(booking_form_json)
        except json.JSONDecodeError as e:
            return Response(
                {"error": f"Invalid JSON format: {str(e)}"},
                status=status.HTTP_400_BAD_REQUEST
            )

        veterinarian_id = full_data.get('veterinarianId')
        customer_id = full_data.get('customerId')
        pet_id = full_data.get('petId')
        category_id = full_data.get('vetCategoryId')
        service_id = full_data.get('vetServiceId')

        # Validate the foreign key IDs
        try:
            veterinarian = Veterinarian.objects.get(pk=veterinarian_id, user=user)
            customer = Customer.objects.get(pk=customer_id, user=user)
            pet = Pet.objects.get(pk=pet_id, user=user)
            category = VetCategories.objects.get(pk=category_id, user=user)
            service = NewVetServiceList.objects.get(pk=service_id, user=user)
        except Veterinarian.DoesNotExist:
            return Response({'error': 'Veterinarian not found'}, status=status.HTTP_400_BAD_REQUEST)
        except Customer.DoesNotExist:
            return Response({'error': 'Customer not found'}, status=status.HTTP_400_BAD_REQUEST)
        except Pet.DoesNotExist:
            return Response({'error': 'Pet not found'}, status=status.HTTP_400_BAD_REQUEST)
        except VetCategories.DoesNotExist:
            return Response({'error': 'Category not found'}, status=status.HTTP_400_BAD_REQUEST)
        except NewVetServiceList.DoesNotExist:
            return Response({'error': 'Service not found'}, status=status.HTTP_400_BAD_REQUEST)
        

        # Now safely access values
        booking_start = datetime.strptime(full_data['booking_start'], '%Y-%m-%d %H:%M')
        booking_end = datetime.strptime(full_data['booking_end'], '%Y-%m-%d %H:%M')
        
        if check_overlapping_bookings(user, booking_start, booking_end):
            return Response({"error": "There is already an overlapping booking for this service provider."}, status=400)
        
        if booking_end <= booking_start:
                return Response({'error': 'Drop-off date must be after pickup date.'}, status=status.HTTP_400_BAD_REQUEST)

        # Check for veterinarian conflicts
        conflicting_boarder_booking = VeterinaryBooking.objects.filter(
            veterinarian=veterinarian,
            status__in=['pending', 'confirmed', 'in_progress'],
            booking_start__lt=booking_end,
            booking_end__gt=booking_start
        ).exists()

        if conflicting_boarder_booking:
            return Response({'error': 'Boarder is not available for the selected date and time range.'},
                            status=status.HTTP_400_BAD_REQUEST)

        # Check for pet conflicts
        conflicting_pet_booking = VeterinaryBooking.objects.filter(
            pet=pet,
            status__in=['pending', 'confirmed', 'in_progress'],
            booking_start__lt=booking_end,
            booking_end__gt=booking_start
        ).exists()

        if conflicting_pet_booking:
            return Response({'error': f"{pet.petName or 'The pet'} already has a booking on the selected date."},
                            status=status.HTTP_400_BAD_REQUEST)

        default_price = service.defaultPrice

        # Prepare data for serializer
        data = {
            'veterinarian': veterinarian_id,
            'customer': customer_id,
            'pet': pet_id,
            'vetCategory': category_id,
            'vetServiceFacility': service_id,
            'booking_start': full_data.get('booking_start'),
            'booking_end': full_data.get('booking_end'),
            'reason': full_data.get('reason'),
            'medicalReport': request.data.get('medicalReport'),  # Assuming medicalReport is a file
            'price': default_price,
            'additionalInfo': full_data.get('additionalInfo'),
            'status': full_data.get('status'),
            'paymentStatus': full_data.get('paymentStatus'),
        }

        serializer = VeterinaryBookingSerializer(data=data, context={'user': user})
        if serializer.is_valid():
            veterinary_booking = serializer.save()

            # Serialize the related model instances
            veterinarian_data = VeterinarianListSerializer(veterinarian, context={'user': user}).data
            customer_data = CustomerSerializer(customer, context={'user': user}).data
            pet_data = PetSerializer(pet, context={'user': user}).data
            category_data = VetCategorySerializer(category, context={'user': user}).data
            service_data = NewVetServiceListSerializer(service, context={'user': user}).data

            # Ensure correct field names are used
            veterinarian_name = veterinarian_data.get('fullName', 'Unknown Veterinarian')
            customer_name = customer_data.get('fullName', 'Unknown Customer')
            pet_name = pet_data.get('petName', 'Unknown Pet')
            price = serializer.validated_data.get('price')

            # Send booking confirmation SMS to customer
            # send_booking_confirmation_sms(
            #     customer_data.get('contact', ''),
            #     veterinarian_name,
            #     veterinarian_data.get('email', ''),
            #     veterinary_booking.bookingDate,
            #     veterinary_booking.bookingTime,
            #     '', '', '', pet_name,
            #     veterinary_booking.price
            # )

            # Send SMS to veterinarian
            # send_booking_confirmation_sms(
            #     veterinarian_data.get('contact', ''),
            #     customer_name,
            #     customer_data.get('email', ''),
            #     veterinary_booking.bookingDate,
            #     veterinary_booking.bookingTime,
            #     '', '', '', pet_name,
            #     veterinary_booking.price
            # )

            response_data = {
                'veterinaryBooking': serializer.data,
                'veterinarian': veterinarian_data,
                'customer': customer_data,
                'pet': pet_data,
                'veterinaryCategoryDetail': category_data,
                'serviceFacility': service_data
            }
            
            return Response(response_data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateVeterinaryBookingAPIView(APIView):
    permission_classes=[AllowAny]

    def post(self, request, pk, *args, **kwargs):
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
            booking = VeterinaryBooking.objects.get(pk=pk)
        except VeterinaryBooking.DoesNotExist:
            return Response({'error': 'Veterinary Booking Id does not found'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = VeterinaryBookingSerializer(booking, data=request.data, partial=True, context={'user': user})

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteVeterinaryBookingAPIView(APIView):
    permission_classes=[AllowAny]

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
        id = request.query_params.get('pk')
        booking = VeterinaryBooking.objects.get(pk=id, user=user)
        booking.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class FetchAllVeterinaryBookingsAPIView(APIView):
    permission_classes=[AllowAny]
    SERVICE_SLUG = 'veterinary'

    def get_main_user_and_permissions(self, user_id):
        """
        Determines if the user_id belongs to a MainUser or Veterinarian (subuser).
        Returns (main_user, is_subuser, subuser_instance, permission_obj)
        """
        try:
            vet = Veterinarian.objects.get(id=user_id)
            main_user = vet.user
            role = vet.roles_permissions

            if role:
                perm = StaffRolesAndPermissions.objects.filter(
                    role=role
                ).first()
                return main_user, True, vet, perm
            return main_user, True, vet, None

        except Veterinarian.DoesNotExist:
            try:
                main_user = MainUser.objects.get(id=user_id)
                return main_user, False, None, None
            except MainUser.DoesNotExist:
                return None, False, None, None

    def attach_bookings_data(self, bookings_data, user):
        for booking in bookings_data:
            customer_id = booking.get('customer')
            pet_id = booking.get('pet')
            veterinarian_id = booking.get('veterinarian')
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

            if veterinarian_id:
                try:
                    vet = Veterinarian.objects.get(pk=veterinarian_id, user=user)
                    booking['serviceProvider_detail'] = VeterinarianListSerializer(vet, context={'user': user}).data
                except Veterinarian.DoesNotExist:
                    booking['serviceProvider_detail'] = 'Veterinarian not found'

            if category_id:
                try:
                    category = VetCategories.objects.get(pk=category_id, user=user)
                    booking['veterinaryCategoryDetail'] = VetCategorySerializer(category, context={'user': user}).data
                except VetCategories.DoesNotExist:
                    booking['veterinaryCategoryDetail'] = 'Category not found'

            if service_id:
                try:
                    service = NewVetServiceList.objects.get(pk=service_id, user=user)
                    booking['veterinaryServiceDetail'] = NewVetServiceListSerializer(service, context={'user': user}).data
                except NewVetServiceList.DoesNotExist:
                    booking['veterinaryServiceDetail'] = 'Service not found'

            booking['veterinaryBookingId'] = booking.get('id')

    def post(self, request, *args, **kwargs):
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            mainUserId = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)
        # user_id = request.data.get('userId')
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
                
                bookings = VeterinaryBooking.objects.filter(user=main_user).order_by('-createdAt')
            else:
                bookings = VeterinaryBooking.objects.filter(user=main_user, veterinarian=subuser_instance).order_by('-createdAt')
        else:
            bookings = VeterinaryBooking.objects.filter(user=main_user).order_by('-createdAt')

        # Pagination logic
        if page_size == -1:
            serializer = VeterinaryBookingSerializer(bookings, many=True, context={'user': main_user})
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

        serializer = VeterinaryBookingSerializer(paginated_bookings, many=True, context={'user': main_user})
        paginated_data = serializer.data
        self.attach_bookings_data(paginated_data, main_user)

        return Response({
            'bookings': paginated_data,
            'total_count': paginator.count,
            'page': page,
            'pages': paginator.num_pages
        }, status=status.HTTP_200_OK)
    
    
class RetrieveVeterinaryBookingAPIView(APIView):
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
        booking = VeterinaryBooking.objects.get(pk=pk, user=user)
        serializer = VeterinaryBookingSerializer(booking, context={'user': user})
        return Response(serializer.data, status=status.HTTP_200_OK)


class SwitchVetBookingStatusAPIView(APIView):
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
            veterinary_booking = VeterinaryBooking.objects.get(pk=id, user=user)
        except VeterinaryBooking.DoesNotExist:
            return Response({'message': 'Veterinary Booking Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = VeterinaryBookingSerializer(veterinary_booking, data=request.data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)