from rest_framework import generics, status
from rest_framework.response import Response
from Settings.models import DaycareBookingConfiguration
from Settings.DaycareBookingConfiguration.serializers import BookingConfigSerializer


class DaycareBookingConfigCreateView(generics.CreateAPIView):
    def post(self, request, *args, **kwargs):
        serializer = BookingConfigSerializer(data=request.data)
        if serializer.is_valid():
            booking_configuration = serializer.save()
            return Response(BookingConfigSerializer(booking_configuration).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DaycareBookingConfigUpdateView(generics.UpdateAPIView):
    def post(self, request, *args, **kwargs):
        id = request.query_params.get('id')
        try:
            daycareBookingAmountId = DaycareBookingConfiguration.objects.get(id=id)
        except DaycareBookingConfiguration.DoesNotexist:
            return Response({'error': 'Day care Booking Amount ID not found.'}, status=status.HTTP_404_NOT_FOUND)
        serializer = DaycareBookingConfiguration( data=request.data, partial=True)
        if serializer.is_valid():
            booking_configuration = serializer.save()
            return Response(BookingConfigSerializer(booking_configuration).data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
