from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from MainApp.models import BoardingBookingModel, BoarderList, BoardingServiceFacility, CustomerModel, PetModel
from .serializers import BoardingBookingSerializer
from MainApp.Services.Boarding.Boarder_list.serializers import BoarderListSerializer
from MainApp.Services.Boarding.Service_facility.serializers import AddServiceFacilitySerializer
from MainApp.Customers.serializers import CustomerSerializer
from MainApp.Customers.pets.serializers import PetSerializer
from MainApp.utils import send_sms, send_booking_confirmation_sms


class CreateBoardingBookingAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        boarder_id = request.data.get('boarderId')
        customer_id = request.data.get('customerId')
        pet_id = request.data.get('petId')
        additional_facility_ids = request.data.get('facilityIds', [])

        # Validate the foreign key IDs
        try:
            boarder = BoarderList.objects.get(pk=boarder_id)
            customer = CustomerModel.objects.get(pk=customer_id)
            pet = PetModel.objects.get(pk=pet_id)
        except BoarderList.DoesNotExist:
            return Response({'error': 'Boarder not found'}, status=status.HTTP_400_BAD_REQUEST)
        except CustomerModel.DoesNotExist:
            return Response({'error': 'Customer not found'}, status=status.HTTP_400_BAD_REQUEST)
        except PetModel.DoesNotExist:
            return Response({'error': 'Pet not found'}, status=status.HTTP_400_BAD_REQUEST)

        # Prepare data for serializer
        data = {
            'boarder': boarder_id,
            'customer': customer_id,
            'pet': pet_id,
            'dropOffDate': request.data.get('dropOffDate'),
            'dropOffTime': request.data.get('dropOffTime'),
            'pickupDate': request.data.get('pickUpDate'),
            'pickupTime': request.data.get('pickUpTime'),
            'dropAndPickupAddresses': request.data.get('dropOffAndPickUpAddress'),
            'additionalInfo': request.data.get('additionalInfo'),
            'status':request.data.get('status'),
            'paymentStatus':request.data.get('paymentStatus')
        }

        serializer = BoardingBookingSerializer(data=data)
        if serializer.is_valid():
            boarding_booking = serializer.save()

            # Add the additional facilities to the instance
            for facility_id in additional_facility_ids:
                try:
                    facility = BoardingServiceFacility.objects.get(pk=facility_id)
                    boarding_booking.additionalFacility.add(facility)
                except BoardingServiceFacility.DoesNotExist:
                    return Response({'error': f'Service Facility with id {facility_id} not found.'},
                                    status=status.HTTP_400_BAD_REQUEST)

            boarding_booking.save()

            # Serialize the related model instances
            boarder_data = BoarderListSerializer(boarder).data
            customer_data = CustomerSerializer(customer).data
            pet_data = PetSerializer(pet).data
            additional_facility_data = [AddServiceFacilitySerializer(BoardingServiceFacility.objects.get(pk=facility_id)).data
                                        for facility_id in additional_facility_ids]

            # Prepare the SMS messages
            # customer_message = (
            #     f"Booking Confirmation:\nBoarder: {boarder_data['fullName']}\nPhone: {boarder_data['contact']}\nEmail: {boarder_data['email']}\n"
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
            send_booking_confirmation_sms(customer_data['contact'], boarder_data['fullName'],
                                          boarder_data['email'],
                                          boarding_booking.dropOffDate, boarding_booking.dropOffTime,
                                          boarding_booking.pickupDate, boarding_booking.pickupTime,
                                          boarding_booking.dropAndPickupAddresses, pet_data['petName'],
                                          boarding_booking.status, boarding_booking.price)

            # Send SMS to boarder
            send_booking_confirmation_sms(boarder_data['contact'], customer_data['fullName'],
                                          customer_data['email'],
                                          boarding_booking.dropOffDate, boarding_booking.dropOffTime,
                                          boarding_booking.pickupDate, boarding_booking.pickupTime,
                                          boarding_booking.dropAndPickupAddresses, pet_data['petName'],
                                          boarding_booking.status, boarding_booking.price)

            response_data = {
                'boardingBooking': serializer.data,
                'boarder': boarder_data,
                'customer': customer_data,
                'pet': pet_data,
                'additionalFacility': additional_facility_data,
            }
            return Response(response_data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateBoardingBookingAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, pk, *args, **kwargs):
        booking = BoardingBookingModel.objects.get(pk=pk)
        serializer = BoardingBookingSerializer(booking, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteBoardingBookingAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        id = request.query_params.get('pk')
        booking = BoardingBookingModel.objects.get(pk=id)
        booking.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ListBoardingBookingsAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        # Retrieve all bookings
        bookings = BoardingBookingModel.objects.all()
        serializer = BoardingBookingSerializer(bookings, many=True)
        response_data = serializer.data

        # Enhance each booking with detailed information
        for booking in response_data:
            booking_id = booking.get('id')
            customer_id = booking.get('customer')
            pet_id = booking.get('pet')
            boarder_id = booking.get('boarder')
            additional_facility_ids = booking.get('additionalFacility', [])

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

            if boarder_id:
                try:
                    boarder = BoarderList.objects.get(pk=boarder_id)
                    boarder_serializer = BoarderListSerializer(boarder)
                    booking['boarderDetail'] = boarder_serializer.data
                except BoarderList.DoesNotExist:
                    booking['boarderDetail'] = 'Boarder not found'

            # Retrieve and serialize additional facilities
            booking['additionalFacilities'] = []
            for facility_id in additional_facility_ids:
                try:
                    facility = BoardingServiceFacility.objects.get(pk=facility_id)
                    facility_serializer = AddServiceFacilitySerializer(facility)
                    booking['additionalFacilities'].append(facility_serializer.data)
                except BoardingServiceFacility.DoesNotExist:
                    booking['additionalFacilities'].append({'id': facility_id, 'detail': 'Facility not found'})

            if booking_id:
                booking['boardingBookingId'] = booking_id

        return Response(response_data, status=status.HTTP_200_OK)


class RetrieveBoardingBookingAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, pk, *args, **kwargs):
        booking = BoardingBookingModel.objects.get(pk=pk)
        serializer = BoardingBookingSerializer(booking)
        return Response(serializer.data, status=status.HTTP_200_OK)


class SwitchBoardingBookingStatusAPIView(APIView):
    def post(self, request):
        id = request.data.get('id')
        bookingStatus = request.data.get('status')
        paymentStatus = request.data.get('paymentStatus')

        try:
            boarding_booking = BoardingBookingModel.objects.get(pk=id)
        except BoardingBookingModel.DoesNotExist:
            return Response({'error': 'Booking ID Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = BoardingBookingSerializer(boarding_booking, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)