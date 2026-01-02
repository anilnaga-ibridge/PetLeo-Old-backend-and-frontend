import json

from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from MainApp.models import VeterinaryBooking, NewVetServiceList, Veterinarian, \
    CustomerModel, PetModel, AllCategories
from .serializers import VeterinaryBookingSerializer, AllCategoriesSerializer, NewVetServiceListSerializer
from MainApp.Customers.serializers import CustomerSerializer
from MainApp.Customers.pets.serializers import PetSerializer
from MainApp.Services.Veterinary.veterinarian_list.serializers import VeterinarianListSerializer


class CreateVeterinaryBookingAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        booking_form_json = request.data.get('bookingForm')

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
            veterinarian = Veterinarian.objects.get(pk=veterinarian_id)
            customer = CustomerModel.objects.get(pk=customer_id)
            pet = PetModel.objects.get(pk=pet_id)
            category = AllCategories.objects.get(pk=category_id)
            service = NewVetServiceList.objects.get(pk=service_id)
        except Veterinarian.DoesNotExist:
            return Response({'error': 'Veterinarian not found'}, status=status.HTTP_400_BAD_REQUEST)
        except CustomerModel.DoesNotExist:
            return Response({'error': 'Customer not found'}, status=status.HTTP_400_BAD_REQUEST)
        except PetModel.DoesNotExist:
            return Response({'error': 'Pet not found'}, status=status.HTTP_400_BAD_REQUEST)
        except AllCategories.DoesNotExist:
            return Response({'error': 'Category not found'}, status=status.HTTP_400_BAD_REQUEST)
        except NewVetServiceList.DoesNotExist:
            return Response({'error': 'Service not found'}, status=status.HTTP_400_BAD_REQUEST)

        # Prepare data for serializer
        data = {
            'veterinarian': veterinarian_id,
            'customer': customer_id,
            'pet': pet_id,
            'vetCategory': category_id,
            'vetServiceFacility': service_id,
            'bookingDate': full_data.get('bookingDate'),
            'bookingTime': full_data.get('bookingTime'),
            'reason': full_data.get('reason'),
            'medicalReport': request.data.get('medicalReport'),  # Assuming medicalReport is a file
            'price': full_data.get('price'),
            'additionalInfo': full_data.get('additionalInfo'),
            'status': full_data.get('status'),
            'paymentStatus': full_data.get('paymentStatus'),
        }

        serializer = VeterinaryBookingSerializer(data=data)

        if serializer.is_valid():
            veterinary_booking = serializer.save()

            # Serialize the related model instances
            veterinarian_data = VeterinarianListSerializer(veterinarian).data
            customer_data = CustomerSerializer(customer).data
            pet_data = PetSerializer(pet).data
            category_data = AllCategoriesSerializer(category).data
            service_data = NewVetServiceListSerializer(service).data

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
    permission_classes = [AllowAny]

    def post(self, request, pk, *args, **kwargs):
        booking = VeterinaryBooking.objects.get(pk=pk)
        serializer = VeterinaryBookingSerializer(booking, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteVeterinaryBookingAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        id = request.query_params.get('pk')
        booking = VeterinaryBooking.objects.get(pk=id)
        booking.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


# class ListVeterinaryBookingsAPIView(APIView):
#     permission_classes = [AllowAny]
#
#     def post(self, request, *args, **kwargs):
#         bookings = VeterinaryBookingModel.objects.all()
#         serializer = VeterinaryBookingSerializer(bookings, many=True)
#         response_data = serializer.data
#
#         # Example of how to add pet details to the response data
#         for booking in response_data:
#             pet_detail = booking.get('pet')
#             booking_id = booking.get('id')
#             if pet_detail:
#                 booking['petDetail'] = pet_detail
#             if booking_id:
#                 booking['VeterinaryBookingId'] = booking_id
#
#         return Response(response_data, status=status.HTTP_200_OK)


class FetchAllVeterinaryBookingsAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):

        # Retrieve all bookings
        bookings = VeterinaryBooking.objects.all()
        serializer = VeterinaryBookingSerializer(bookings, many=True)
        response_data = serializer.data

        # Enhance each booking with detailed information
        for booking in response_data:
            booking_id = booking.get('id')
            customer_id = booking.get('customer')
            pet_id = booking.get('pet')
            veterinarian_id = booking.get('veterinarian')
            category_id = booking.get('vetCategory')  # Assume this is not a list
            service_id = booking.get('vetServiceFacility')  # Assume this is not a list

            # Retrieve and serialize related data
            if customer_id:
                try:
                    customer = CustomerModel.objects.get(pk=customer_id)
                    customer_serializer = CustomerSerializer(customer)
                    booking['customerDetail'] = customer_serializer.data
                except CustomerModel.DoesNotExist:
                    booking['customerDetail'] = 'Customer not found'

            if pet_id:
                try:
                    pet = PetModel.objects.get(pk=pet_id)
                    pet_serializer = PetSerializer(pet)
                    booking['petDetail'] = pet_serializer.data
                    booking['pets'] = pet_serializer.data
                except PetModel.DoesNotExist:
                    booking['petDetail'] = 'Pet not found'
                    booking['pets'] = None

            if veterinarian_id:
                try:
                    veterinarian = Veterinarian.objects.get(pk=veterinarian_id)
                    veterinarian_serializer = VeterinarianListSerializer(veterinarian)
                    booking['veterinarianDetail'] = veterinarian_serializer.data
                except Veterinarian.DoesNotExist:
                    booking['veterinarianDetail'] = 'Veterinarian not found'

            # Handle category (assuming it's a single category)
            if category_id:
                try:
                    category = AllCategories.objects.get(pk=category_id)
                    category_serializer = AllCategoriesSerializer(category)
                    booking['veterinaryCategoryDetail'] = category_serializer.data
                except AllCategories.DoesNotExist:
                    booking['veterinaryCategoryDetail'] = 'Category not found'

            # Handle service (assuming it's a single service)
            if service_id:
                try:
                    service = NewVetServiceList.objects.get(pk=service_id)
                    service_serializer = NewVetServiceListSerializer(service)
                    booking['veterinaryServiceDetail'] = service_serializer.data
                except NewVetServiceList.DoesNotExist:
                    booking['veterinaryServiceDetail'] = 'Service not found'

            if booking_id:
                booking['veterinaryBookingId'] = booking_id

        return Response(response_data, status=status.HTTP_200_OK)


class RetrieveVeterinaryBookingAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, pk, *args, **kwargs):
        booking = VeterinaryBooking.objects.get(pk=pk)
        serializer = VeterinaryBookingSerializer(booking)
        return Response(serializer.data, status=status.HTTP_200_OK)


class SwitchVetBookingStatusAPIView(APIView):
    def post(self, request):
        id = request.data.get('id')
        bookingStatus = request.data.get('status')
        paymentStatus = request.data.get('paymentStatus')

        try:
            veterinary_booking = VeterinaryBooking.objects.get(pk=id)
        except VeterinaryBooking.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = VeterinaryBookingSerializer(veterinary_booking, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)