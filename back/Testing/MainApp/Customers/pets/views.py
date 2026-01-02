from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404

from ...models import PetModel, CustomerModel
from .serializers import PetSerializer


class CreatePetAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        owner_id = request.query_params.get('pk')

        if not owner_id:
            return Response({"detail": "owner_id is required."}, status=status.HTTP_400_BAD_REQUEST)

        owner = CustomerModel.objects.get(pk=owner_id)

        serializer = PetSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(owner=owner)
            response_data = serializer.data
            response_data['owner_id'] = owner_id
            return Response(response_data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdatePetAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        pet_id = request.query_params.get('id')
        owner_id = request.query_params.get('pk')

        if not owner_id:
            return Response({"detail": "owner_id is required."}, status=status.HTTP_400_BAD_REQUEST)

        owner = CustomerModel.objects.get(pk=owner_id)
        pet = PetModel.objects.get(pk=pet_id, owner=owner)

        serializer = PetSerializer(pet, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save(owner=owner)
            response_data = serializer.data
            response_data['owner_id'] = owner_id
            return Response(response_data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeletePetAPIView(APIView):
    def post(self, request, *args, **kwargs):
        pet_id = request.query_params.get('id')
        owner_id = request.query_params.get('pk')

        if not pet_id or not owner_id:
            return Response({'detail': 'pet_id and owner_id are required.'}, status=status.HTTP_400_BAD_REQUEST)

        pet = PetModel.objects.get(id=pet_id, owner=owner_id)

        pet.delete()
        return Response({'detail': 'Pet deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class ListPetsByOwnerAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        owner_id = request.query_params.get('pk')

        if not owner_id:
            return Response({"detail": "owner_id is required."}, status=status.HTTP_400_BAD_REQUEST)

        owner = CustomerModel.objects.get(pk=owner_id)

        pets = PetModel.objects.filter(owner=owner)
        serializer = PetSerializer(pets, many=True)

        return Response(serializer.data, status=status.HTTP_200_OK)


# here we maintain separate api call call file there write all api call like
# fecthCustomer,fetchboar I tried... it did not work.