from rest_framework import generics, status
from rest_framework.response import Response
from Settings.models import BookingConfiguration
from Settings.BoardingBookingConfiguration.serializers import BookingConfigSerializer


class BoardingBookingConfigCreateView(generics.CreateAPIView):
    queryset = BookingConfiguration.objects.all()
    serializer_class = BookingConfigSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            booking_configuration = serializer.save()
            return Response(BookingConfigSerializer(booking_configuration).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class BoardingBookingConfigUpdateView(generics.UpdateAPIView):
    queryset = BookingConfiguration.objects.all()
    serializer_class = BookingConfigSerializer

    def post(self, request, *args, **kwargs):
        booking_configuration = self.get_object()
        serializer = self.get_serializer(booking_configuration, data=request.data, partial=True)
        if serializer.is_valid():
            booking_configuration = serializer.save()
            return Response(BookingConfigSerializer(booking_configuration).data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
