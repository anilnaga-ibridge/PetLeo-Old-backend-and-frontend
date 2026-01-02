import json

from django.core.exceptions import ObjectDoesNotExist, ValidationError
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from uuid import UUID


from MainApp.models import (Walker, WalkingBooking, WalkingDurationList, CustomerModel, PetModel)
from MainApp.Customers.serializers import CustomerSerializer
from MainApp.Customers.pets.serializers import PetSerializer
from MainApp.utils import send_sms, send_booking_confirmation_sms
from MainApp.Services.Walking.walking_bookings.serializers import (WalkingBookingSerializer, WalkerSerializer,
                                                                   WalkingDurationListSerializer, PetSerializer,
                                                                   CustomerSerializer)


class CreateWalkingBookingAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        full_data = request.data
        print('full_data:', full_data)

        walker_id = full_data.get('walkerId')
        customer_id = full_data.get('customerId')
        pet_id = full_data.get('petId')
        duration_id = full_data.get('durationId')
        print('walker_id:', walker_id)
        print('customer_id:', customer_id)
        print('pet_id:', pet_id)
        print('duration_id:', walker_id)


        try:
            UUID(walker_id)
            UUID(customer_id)
            UUID(pet_id)
        except ValueError:
            return Response({"error": "One or more IDs are not valid UUIDs."}, status=status.HTTP_400_BAD_REQUEST)
        # Validate the foreign key IDs
        try:
            walker = Walker.objects.get(id=walker_id)
            customer = CustomerModel.objects.get(pk=customer_id)
            pet = PetModel.objects.get(pk=pet_id)
            duration = WalkingDurationList.objects.get(pk=duration_id)
        except Walker.DoesNotExist:
            return Response({'error': 'Walker not found'}, status=status.HTTP_400_BAD_REQUEST)
        except CustomerModel.DoesNotExist:
            return Response({'error': 'Customer not found'}, status=status.HTTP_400_BAD_REQUEST)
        except PetModel.DoesNotExist:
            return Response({'error': 'Pet not found'}, status=status.HTTP_400_BAD_REQUEST)
        # except AllCategories.DoesNotExist:
        #     return Response({'error': 'Category not found'}, status=status.HTTP_400_BAD_REQUEST)
        except WalkingDurationList.DoesNotExist:
            return Response({'error': 'Duration not found'}, status=status.HTTP_400_BAD_REQUEST)

        # Prepare data for serializer
        data = {
            'walker': walker_id,
            'customer': customer_id,
            'pet': pet_id,
            'duration': duration_id,
            'bookingDate': full_data.get('bookingDate'),
            'bookingTime': full_data.get('bookingTime'),
            'price': full_data.get('price'),
            'additionalInfo': full_data.get('additionalInfo'),
            'dropAndPickupAddress': full_data.get('dropAndPickupAddress'),
        }

        serializer = WalkingBookingSerializer(data=data)

        if serializer.is_valid():
            walking_booking = serializer.save()

            # Serialize the related model instances
            walker_data = WalkerSerializer(walker).data
            customer_data = CustomerSerializer(customer).data
            pet_data = PetSerializer(pet).data
            duration_data = WalkingDurationListSerializer(duration).data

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
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        pk = request.query_params.get('pk')
        if not pk:
            return Response({"detail": "Primary key (pk) is required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            booking = WalkingBooking.objects.get(pk=pk)
        except ObjectDoesNotExist:
            return Response({"detail": "Booking not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = WalkingBookingSerializer(booking, data=request.data, partial=True)

        try:
            if serializer.is_valid(raise_exception=True):
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
        except ValidationError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"detail": "An unexpected error occurred: " + str(e)},
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class DeleteWalkingBookingAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        pk = request.query_params.get('pk')
        if not pk:
            return Response({"detail": "Primary key (pk) is required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            booking = WalkingBooking.objects.get(pk=pk)
        except ObjectDoesNotExist:
            return Response({"detail": "Booking not found."}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"detail": "An unexpected error occurred: " + str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        try:
            booking.delete()
            return Response({"detail": "Booking successfully deleted."}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"detail": "Failed to delete booking: " + str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class FetchAllWalkingBookingsAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):

        # Retrieve all bookings
        bookings = WalkingBooking.objects.all()
        serializer = WalkingBookingSerializer(bookings, many=True)
        response_data = serializer.data

        # Enhance each booking with detailed information
        for booking in response_data:
            booking_id = booking.get('id')
            customer_id = booking.get('customer')
            pet_id = booking.get('pet')
            walker_id = booking.get('walker')
            duration_id = booking.get('duration')  # Assume this is not a list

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

            if walker_id:
                try:
                    walker = Walker.objects.get(pk=walker_id)
                    trainer_serializer = WalkerSerializer(walker)
                    booking['walkerDetail'] = trainer_serializer.data
                except Walker.DoesNotExist:
                    booking['walkerDetail'] = 'Walker not found'

            # Handle duration (assuming it's a single duration)
            if duration_id:
                try:
                    duration = WalkingDurationList.objects.get(pk=duration_id)
                    service_serializer = WalkingDurationListSerializer(duration)
                    booking['durationDetail'] = service_serializer.data
                except WalkingDurationList.DoesNotExist:
                    booking['durationDetail'] = 'Service not found'

            if booking_id:
                booking['trainingBookingId'] = booking_id

        return Response(response_data, status=status.HTTP_200_OK)


class SwitchWalkingBookingStatusAPIView(APIView):
    def post(self, request):
        id = request.data.get('id')
        bookingStatus = request.data.get('status')
        paymentStatus = request.data.get('paymentStatus')

        try:
            walkingBooking = WalkingBooking.objects.get(pk=id)
        except WalkingBooking.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = WalkingBookingSerializer(walkingBooking, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)