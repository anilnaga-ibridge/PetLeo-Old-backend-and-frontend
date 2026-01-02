from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404

from Customers.models import Pet, Customer
from ServiceProvider.models import MainUser
from .serializers import PetSerializer
from DynamicPets.models import PetType, PetBreed
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed


# class CreatePetAPIView(APIView):
#     permission_classes = [AllowAny]

#     def post(self, request, *args, **kwargs):
#         print('req.data', request.data)
#         owner_id = request.query_params.get('pk')
#         mainUserId = request.query_params.get('userId')
#         petType = request.data.get('petType')
#         breed = request.data.get('breed')
#         print('req.data', request.data)
        
#         print('owner_id, mainUserId, petType, breed', owner_id, mainUserId, petType, breed)

#         if not mainUserId:
#             return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             user = MainUser.objects.get(id=mainUserId)
#         except MainUser.DoesNotExist:
#             return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

#         if not owner_id:
#             return Response({"detail": "owner_id is required."}, status=status.HTTP_400_BAD_REQUEST)

#         owner = Customer.objects.get(pk=owner_id, user=user)

#         serializer = PetSerializer(data=request.data, context={'user': user})

#         if serializer.is_valid():
#             serializer.save(owner=owner)
#             response_data = serializer.data
#             response_data['owner_id'] = owner_id
#             return Response(response_data, status=status.HTTP_201_CREATED)

#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CreatePetAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        data = request.data.copy()
        owner_id = request.query_params.get('pk')
        # mainUserId = request.query_params.get('userId')
        petType = request.data.get('petType')
        breed = request.data.get('breed')
        
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            mainUserId = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)

        # Get PetType and Breed from custom codes
        try:
            pet_type = PetType.objects.get(id=petType)
            breed = PetBreed.objects.get(id=breed)
        except PetType.DoesNotExist:
            return Response({'error': 'Invalid petType code.'}, status=400)
        except PetBreed.DoesNotExist:
            return Response({'error': 'Invalid breed code.'}, status=400)

        # Replace string codes with actual objects or IDs
        data['petType'] = str(pet_type.id)  # or use pet_type if using serializer directly
        data['breed'] = str(breed.id)
        
        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        if not owner_id:
            return Response({"detail": "owner_id is required."}, status=status.HTTP_400_BAD_REQUEST)

        owner = Customer.objects.get(pk=owner_id, user=user)

        # Attach foreign keys for owner and main user
        data['owner'] = owner_id
        data['user'] = mainUserId

        serializer = PetSerializer(data=data, context={'user': user})
        if serializer.is_valid():
            serializer.save(owner=owner)
            return Response({
                'results': serializer.data,
                'message': 'Pet added successfully.'
            }, status=201)
        else:
            return Response({'error': serializer.errors}, status=400)


class UpdatePetAPIView(APIView):
    permission_classes=[AllowAny]

    def post(self, request, *args, **kwargs):
        pet_id = request.query_params.get('id')
        owner_id = request.query_params.get('pk')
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

        if not owner_id:
            return Response({"detail": "owner_id is required."}, status=status.HTTP_400_BAD_REQUEST)

        owner = Customer.objects.get(pk=owner_id, user=user)
        pet = Pet.objects.get(pk=pet_id, owner=owner, user=user)

        serializer = PetSerializer(pet, data=request.data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save(owner=owner)
            response_data = dict(serializer.data)  # Ensure it's a dict
            response_data['owner_id'] = owner_id
            return Response(response_data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeletePetAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request, *args, **kwargs):
        pet_id = request.query_params.get('petId')
        owner_id = request.query_params.get('ownerId')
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

        if not pet_id or not owner_id:
            return Response({'detail': 'pet_id and owner_id are required.'}, status=status.HTTP_400_BAD_REQUEST)

        pet = Pet.objects.get(id=pet_id, owner=owner_id, user=user)

        pet.delete()
        return Response({'detail': 'Pet deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class ListPetsByOwnerAPIView(APIView):
    permission_classes=[AllowAny]

    def post(self, request, *args, **kwargs):
        owner_id = request.query_params.get('pk')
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

        if not owner_id:
            return Response({"error": "owner_id is required."}, status=status.HTTP_400_BAD_REQUEST)

        owner = Customer.objects.get(pk=owner_id, user=user)

        pets = Pet.objects.filter(owner=owner, user=user)
        serializer = PetSerializer(pets, many=True, context={'user': user})

        return Response(serializer.data, status=status.HTTP_200_OK)


class FetchAllPetsAPI(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        pets = Pet.objects.all().order_by('-createdAt')
        
        if not pets:
            return Response({'message': 'No pets found'}, status=status.HTTP_204_NO_CONTENT)
        
        serializer = PetSerializer(pets, many=True)
        return Response({'pets': serializer.data}, status=status.HTTP_200_OK)