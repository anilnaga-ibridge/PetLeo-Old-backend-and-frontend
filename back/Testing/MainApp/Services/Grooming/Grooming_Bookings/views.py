import json

from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from MainApp.models import (GroomingBooking, AllCategories, GroomingSubCategoryList, GroomingServiceList, Groomer,
    CustomerModel, PetModel)
from .serializers import GroomingBookingSerializer
# from MainApp.Services.Boarding.Boarder_list.serializers import BoarderListSerializer
# from MainApp.Services.Boarding.Service_facility.serializers import AddServiceFacilitySerializer
from MainApp.Customers.serializers import CustomerSerializer
from MainApp.Customers.pets.serializers import PetSerializer
from MainApp.utils import send_sms, send_booking_confirmation_sms
from MainApp.Services.Grooming.Groomer_list.serializers import GroomingCategoryListSerializer, GroomerListSerializer
from MainApp.Services.Grooming.Groomer_list.serializers import GroomerListSerializer
from ..Service_list.serializers import GroomingServiceListSerializer


class CreateGroomingBookingAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        full_data = request.data
        groomer_id = full_data.get('groomerId')
        customer_id = full_data.get('customerId')
        pet_id = full_data.get('petId')
        # category_id = full_data.get('groomingCategory')
        service_id = full_data.get('groomingServiceFacility')

        # Validate the foreign key IDs
        try:
            groomer = Groomer.objects.get(id=groomer_id)
            customer = CustomerModel.objects.get(pk=customer_id)
            pet = PetModel.objects.get(pk=pet_id)
            # category = AllCategories.objects.get(pk=category_id)
            service = GroomingServiceList.objects.get(pk=service_id)
        except Groomer.DoesNotExist:
            return Response({'error': 'Groomer not found'}, status=status.HTTP_400_BAD_REQUEST)
        except CustomerModel.DoesNotExist:
            return Response({'error': 'Customer not found'}, status=status.HTTP_400_BAD_REQUEST)
        except PetModel.DoesNotExist:
            return Response({'error': 'Pet not found'}, status=status.HTTP_400_BAD_REQUEST)
        # except AllCategories.DoesNotExist:
        #     return Response({'error': 'Category not found'}, status=status.HTTP_400_BAD_REQUEST)
        except GroomingServiceList.DoesNotExist:
            return Response({'error': 'Service not found'}, status=status.HTTP_400_BAD_REQUEST)

        # Prepare data for serializer
        data = {
            'groomer': groomer_id,
            'customer': customer_id,
            'pet': pet_id,
            # 'groomingCategory': category_id,
            'groomingServiceFacility': service_id,
            'bookingDate': full_data.get('bookingDate'),
            'bookingTime': full_data.get('bookingTime'),
            'price': full_data.get('price'),
            'additionalInfo': full_data.get('additionalInfo'),
        }

        serializer = GroomingBookingSerializer(data=data)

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
    permission_classes = [AllowAny]

    def post(self, request, pk, *args, **kwargs):
        booking = GroomingBooking.objects.get(pk=pk)
        serializer = GroomingBookingSerializer(booking, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteGroomingBookingAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        id = request.query_params.get('pk')
        booking = GroomingBooking.objects.get(pk=id)
        booking.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class FetchAllGroomingBookingsAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        # Retrieve all bookings
        bookings = GroomingBooking.objects.all()
        serializer = GroomingBookingSerializer(bookings, many=True)
        response_data = serializer.data

        # Enhance each booking with detailed information
        for booking in response_data:
            booking_id = booking.get('id')
            customer_id = booking.get('customer')
            pet_id = booking.get('pet')
            groomer_id = booking.get('groomer')
            category_id = booking.get('groomingCategory')  # Assume this is not a list
            service_id = booking.get('groomingServiceFacility')  # Assume this is not a list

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

            if groomer_id:
                try:
                    groomer = Groomer.objects.get(pk=groomer_id)
                    groomer_serializer = GroomerListSerializer(groomer)
                    booking['groomerDetail'] = groomer_serializer.data
                except Groomer.DoesNotExist:
                    booking['groomerDetail'] = 'Groomer not found'

            # Handle category (assuming it's a single category)
            if category_id:
                try:
                    category = GroomingSubCategoryList.objects.get(pk=category_id)
                    category_serializer = GroomingCategoryListSerializer(category)
                    booking['groomingCategoryDetail'] = category_serializer.data
                except GroomingSubCategoryList.DoesNotExist:
                    booking['groomingCategoryDetail'] = 'Category not found'

            # Handle service (assuming it's a single service)
            if service_id:
                try:
                    service = GroomingServiceList.objects.get(pk=service_id)
                    service_serializer = GroomingServiceListSerializer(service)
                    booking['serviceFacilityDetail'] = service_serializer.data
                except GroomingServiceList.DoesNotExist:
                    booking['serviceFacilityDetail'] = 'Service not found'

            if booking_id:
                booking['groomingBookingId'] = booking_id

        return Response(response_data, status=status.HTTP_200_OK)


class RetrieveGroomingBookingAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, pk, *args, **kwargs):
        booking = GroomingBooking.objects.get(pk=pk)
        serializer = GroomingBookingSerializer(booking)
        return Response(serializer.data, status=status.HTTP_200_OK)


class SwitchGroomingBookingStatusAPIView(APIView):
    def post(self, request):
        id = request.data.get('id')
        bookingStatus = request.data.get('status')
        paymentStatus = request.data.get('paymentStatus')

        try:
            grooming_booking = GroomingBooking.objects.get(pk=id)
        except GroomingBooking.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = GroomingBookingSerializer(grooming_booking, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
