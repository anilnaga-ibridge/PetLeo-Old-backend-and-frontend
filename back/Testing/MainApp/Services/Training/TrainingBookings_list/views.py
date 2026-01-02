import json

from django.core.exceptions import ObjectDoesNotExist, ValidationError
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from uuid import UUID


from MainApp.models import (Trainer, TrainingBooking, TrainingServiceFacility, CustomerModel, PetModel)
from MainApp.Customers.serializers import CustomerSerializer
from MainApp.Customers.pets.serializers import PetSerializer
from MainApp.utils import send_sms, send_booking_confirmation_sms
from MainApp.Services.Training.TrainingBookings_list.serializers import TrainingBookingSerializer, TrainingServiceFacilitySerializer, PetSerializer, CustomerSerializer
from MainApp.Services.Training.Trainer_list.serializers import TrainerListSerializer


class CreateTrainingBookingAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        full_data = request.data
        trainer_id = full_data.get('trainerId')
        customer_id = full_data.get('customerId')
        pet_id = full_data.get('petId')
        service_id = full_data.get('trainingServiceFacility')

        try:
            UUID(trainer_id)
            UUID(customer_id)
            UUID(pet_id)
        except ValueError:
            return Response({"error": "One or more IDs are not valid UUIDs."}, status=status.HTTP_400_BAD_REQUEST)
        # Validate the foreign key IDs
        try:
            trainer = Trainer.objects.get(id=trainer_id)
            customer = CustomerModel.objects.get(pk=customer_id)
            pet = PetModel.objects.get(pk=pet_id)
            service = TrainingServiceFacility.objects.get(pk=service_id)
        except Trainer.DoesNotExist:
            return Response({'error': 'Trainer not found'}, status=status.HTTP_400_BAD_REQUEST)
        except CustomerModel.DoesNotExist:
            return Response({'error': 'Customer not found'}, status=status.HTTP_400_BAD_REQUEST)
        except PetModel.DoesNotExist:
            return Response({'error': 'Pet not found'}, status=status.HTTP_400_BAD_REQUEST)
        # except AllCategories.DoesNotExist:
        #     return Response({'error': 'Category not found'}, status=status.HTTP_400_BAD_REQUEST)
        except TrainingServiceFacility.DoesNotExist:
            return Response({'error': 'Service not found'}, status=status.HTTP_400_BAD_REQUEST)

        # Prepare data for serializer
        data = {
            'trainer': trainer_id,
            'customer': customer_id,
            'pet': pet_id,
            'trainingServiceFacility': service_id,
            'bookingDate': full_data.get('bookingDate'),
            'bookingTime': full_data.get('bookingTime'),
            'price': full_data.get('price'),
            'additionalInfo': full_data.get('additionalInfo'),
        }

        serializer = TrainingBookingSerializer(data=data)

        if serializer.is_valid():
            training_booking = serializer.save()

            # Serialize the related model instances
            trainer_data = TrainerListSerializer(trainer).data
            customer_data = CustomerSerializer(customer).data
            pet_data = PetSerializer(pet).data
            serviceFacility_data = TrainingServiceFacilitySerializer(service).data

            response_data = {
                'trainingBooking': serializer.data,
                'trainerDetail': trainer_data,
                'customerDetail': customer_data,
                'petDetail': pet_data,
                'serviceFacilityDetail': serviceFacility_data
            }
            return Response(response_data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateTrainingBookingAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        pk = request.query_params.get('pk')
        if not pk:
            return Response({"detail": "Primary key (pk) is required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            booking = TrainingBooking.objects.get(pk=pk)
        except ObjectDoesNotExist:
            return Response({"detail": "Booking not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = TrainingBookingSerializer(booking, data=request.data, partial=True)

        try:
            if serializer.is_valid(raise_exception=True):
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
        except ValidationError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"detail": "An unexpected error occurred: " + str(e)},
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class DeleteTrainingBookingAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        pk = request.query_params.get('pk')
        if not pk:
            return Response({"detail": "Primary key (pk) is required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            booking = TrainingBooking.objects.get(pk=pk)
        except ObjectDoesNotExist:
            return Response({"detail": "Booking not found."}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"detail": "An unexpected error occurred: " + str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        try:
            booking.delete()
            return Response({"detail": "Booking successfully deleted."}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"detail": "Failed to delete booking: " + str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class FetchAllTrainingBookingsAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):

        # Retrieve all bookings
        bookings = TrainingBooking.objects.all()
        serializer = TrainingBookingSerializer(bookings, many=True)
        response_data = serializer.data

        # Enhance each booking with detailed information
        for booking in response_data:
            booking_id = booking.get('id')
            customer_id = booking.get('customer')
            pet_id = booking.get('pet')
            trainer_id = booking.get('trainer')
            service_id = booking.get('trainingServiceFacility')  # Assume this is not a list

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

            if trainer_id:
                try:
                    trainer = Trainer.objects.get(pk=trainer_id)
                    trainer_serializer = TrainerListSerializer(trainer)
                    booking['trainerDetail'] = trainer_serializer.data
                except Trainer.DoesNotExist:
                    booking['trainerDetail'] = 'Trainer not found'

            # Handle service (assuming it's a single service)
            if service_id:
                try:
                    service = TrainingServiceFacility.objects.get(pk=service_id)
                    service_serializer = TrainingServiceFacilitySerializer(service)
                    booking['serviceFacilityDetail'] = service_serializer.data
                except TrainingServiceFacility.DoesNotExist:
                    booking['serviceFacilityDetail'] = 'Service not found'

            if booking_id:
                booking['trainingBookingId'] = booking_id

        return Response(response_data, status=status.HTTP_200_OK)


class SwitchTrainingBookingStatusAPIView(APIView):
    def post(self, request):
        id = request.data.get('id')
        bookingStatus = request.data.get('status')
        paymentStatus = request.data.get('paymentStatus')

        try:
            training_booking = TrainingBooking.objects.get(pk=id)
        except TrainingBooking.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = TrainingBookingSerializer(training_booking, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)