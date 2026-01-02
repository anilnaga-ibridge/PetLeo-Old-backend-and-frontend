from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response
from .serializers import AddServiceFacilitySerializer
from MainApp.models import BoardingServiceFacility


class AddServiceFacilityAPIView(APIView):
    def post(self, request):
        serializer = AddServiceFacilitySerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({'facilityData': serializer.data}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateServiceFacilityAPIView(APIView):
    def post(self, request):
        id = request.query_params.get('id')
        try:
            facility = BoardingServiceFacility.objects.get(pk=id)
        except BoardingServiceFacility.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = AddServiceFacilitySerializer(facility, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteServiceFacilityAPIView(APIView):
    def post(self, request):
        id = request.data.get('id')
        try:
            facility = BoardingServiceFacility.objects.get(pk=id)
        except BoardingServiceFacility.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        facility.delete()
        return Response({'detail': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class FetchAllServiceFacilitiesAPIView(APIView):
    def post(self, request):
        facilities = BoardingServiceFacility.objects.all().order_by('-createdAt')
        serializer = AddServiceFacilitySerializer(facilities, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class FetchServiceFacilityByIdAPIView(APIView):
    permission_classes = [AllowAny]  # Adjust permissions as needed

    def post(self, request):
        # Expect 'id' to be provided in the request data for POST requests
        facility_id = request.query_params.get('id')

        if facility_id is None:
            return Response({'detail': 'ID not provided.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            facility = BoardingServiceFacility.objects.get(pk=facility_id)
        except BoardingServiceFacility.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = AddServiceFacilitySerializer(facility)
        return Response(serializer.data, status=status.HTTP_200_OK)


class SwitchStatusAPIView(APIView):
    def post(self, request):
        id = request.data.get('id')
        facilityStatus = request.data.get('status')

        try:
            facility = BoardingServiceFacility.objects.get(pk=id)
        except BoardingServiceFacility.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = AddServiceFacilitySerializer(facility, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

