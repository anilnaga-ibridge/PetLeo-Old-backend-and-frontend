from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.paginator import Paginator
from django.db.models import Q
from DynamicPets.models import PetType, PetBreed
from .serializers import PetBreedSerializer
from DynamicPets.serializers import PetTypeSerializer
from rest_framework.pagination import PageNumberPagination
from django.db.models import Prefetch
from SuperAdmin.permissions import IsAuthenticatedOrSuperAdmin, IsSuperAdmin, IsSuperAdminOrActiveMainUser, IsSuperAdminOrVerifiedMainUser


# class CreateDynamicPetBreedAPI(APIView):
#     def post(self, request):
#         petTypeId = request.data.get('petType')
#         new_breeds = request.data.get('breed')

#         if not petTypeId or not new_breeds:
#             return Response({'error': 'Missing required fields.'}, status=status.HTTP_400_BAD_REQUEST)

#         if not isinstance(new_breeds, list):
#             return Response({'error': 'Breed must be a list.'}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             petType = PetType.objects.get(id=petTypeId)
#         except PetType.DoesNotExist:
#             return Response({'error': 'Pet-Type does not exist.'}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             pet_breed = PetBreed.objects.get(petType=petType)

#             # ✅ Merge new breeds into existing breeds without duplicates
#             updated_breeds = list(set(pet_breed.breed + new_breeds))

#             pet_breed.breed = updated_breeds
#             pet_breed.save()

#             message = "Pet-breeds updated successfully."

#         except PetBreed.DoesNotExist:
#             # ✅ Create new record if not exists
#             pet_breed = PetBreed.objects.create(
#                 petType=petType,
#                 breed=new_breeds
#             )
#             message = "Pet-breeds created successfully."

#         serializer = PetBreedSerializer(pet_breed)
#         print('serializer', serializer)
#         return Response({
#             'results': serializer.data,
#             'message': message
#         }, status=status.HTTP_200_OK)
    

class CreateDynamicPetBreedAPI(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    
    def post(self, request):
        petTypeId = request.data.get('petType')
        new_breeds = request.data.get('breed')

        if not petTypeId or not new_breeds:
            return Response({'error': 'Missing required fields.'}, status=status.HTTP_400_BAD_REQUEST)

        if not isinstance(new_breeds, list):
            return Response({'error': 'Breed must be a list.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            petType = PetType.objects.get(id=petTypeId)
        except PetType.DoesNotExist:
            return Response({'error': 'Pet-Type does not exist.'}, status=status.HTTP_400_BAD_REQUEST)

        created_breeds = []

        for breed_name in new_breeds:
            # Skip if already exists
            if PetBreed.objects.filter(petType=petType, breed__iexact=breed_name.strip()).exists():
                continue
            pet_breed = PetBreed(petType=petType, breed=breed_name.strip())
            pet_breed.save()
            created_breeds.append(pet_breed)

        if not created_breeds:
            return Response({'message': 'No new breeds were added (they might already exist).'}, status=status.HTTP_200_OK)

        serializer = PetBreedSerializer(created_breeds, many=True)
        return Response({
            'results': serializer.data,
            'message': 'Pet-breeds created successfully.'
        }, status=status.HTTP_201_CREATED)


# class FetchAllDynamicPetBreedsAPI(APIView):
#     def post(self, request):
#         try:
            # page = int(request.data.get('page', 1))
            # page_size = int(request.data.get('page_size', 10))
            # search_query = request.data.get('q', '').strip().lower()

#             petBreed_queryset = PetBreed.objects.all().order_by('breed')

            # if search_query:
            #     petBreed_queryset = petBreed_queryset.filter(
            #         Q(breed__icontains=search_query)
            #     )

            # # If page_size is -1, return all
            # if page_size == -1:
            #     serializer = PetBreedSerializer(petBreed_queryset, many=True)
            #     formatted_data = {item['breed']: item for item in serializer.data}
            #     return Response({
            #         'results': serializer.data,
            #         'total_count': petBreed_queryset.count(),
            #         'page': 1,
            #         'pages': 1,
            #         'formatted_results': formatted_data,
            #     }, status=status.HTTP_200_OK)

            # # Pagination
            # paginator = Paginator(petBreed_queryset, page_size)
            # page_obj = paginator.get_page(page)

#             serializer = PetBreedSerializer(page_obj, many=True)
#             formatted_data = {item['breed']: item for item in serializer.data}

#             return Response({
#                 'total_count': paginator.count,
#                 'pages': paginator.num_pages,
#                 'page': page_obj.number,
#                 'results': serializer.data,
#                 'formatted_results': formatted_data,
#             }, status=status.HTTP_200_OK)

#         except ValueError:
#             return Response({'error': 'Invalid page or page_size value'}, status=status.HTTP_400_BAD_REQUEST)
#         except Exception as e:
#             return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    

class FetchAllDynamicPetBreedsAPI(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    
    def post(self, request):
        page = int(request.data.get('page', 1))
        page_size = int(request.data.get('page_size', 10))
        search_query = request.data.get('q', '').strip().lower()

        # Base queryset with related breeds
        pet_type_queryset = PetType.objects.prefetch_related(
            Prefetch('breeds', queryset=PetBreed.objects.all())
        ).order_by('name')

        # Filter if search_query exists (search in breed names)
        if search_query:
            pet_type_queryset = pet_type_queryset.filter(
                breeds__breed__icontains=search_query
            ).distinct()

        # If page_size is -1, return all results without pagination
        if page_size == -1:
            results = []
            for pet_type in pet_type_queryset:
                breeds = [breed.breed for breed in pet_type.breeds.all()]
                results.append({
                    "id": pet_type.id,
                    "name": pet_type.name,
                    "key": pet_type.key,
                    "breeds": breeds
                })

            formatted_results = {item['name']: item for item in results}
            return Response({
                'results': results,
                'total_count': len(results),
                'page': 1,
                'pages': 1,
                'formatted_results': formatted_results,
            }, status=status.HTTP_200_OK)

        # Paginate
        paginator = Paginator(pet_type_queryset, page_size)
        page_obj = paginator.get_page(page)

        results = []
        for pet_type in page_obj.object_list:
            breeds = [breed.breed for breed in pet_type.breeds.all()]
            results.append({
                "id": pet_type.id,
                "name": pet_type.name,
                "key": pet_type.key,
                "breeds": breeds
            })

        formatted_results = {item['name']: item for item in results}

        return Response({
            "total_count": paginator.count,
            "pages": paginator.num_pages,
            "page": page_obj.number,
            "results": results,
            "formatted_results": formatted_results
        }, status=status.HTTP_200_OK)


# class UpdateDynamicPetBreedAPI(APIView):
#     permission_classes = [IsAuthenticatedOrSuperAdmin]
    
#     def post(self, request):
#         print('req.data:', request.data)
#         petTypeData = request.data.get('petType')
#         breed = request.data.get('breed')  # Expecting list of breeds
#         if not petTypeData or not breed:
#             return Response({'error': 'Missing required fields.'}, status=status.HTTP_400_BAD_REQUEST)

#         # extract id and name safely
#         petTypeId = petTypeData.get('id') if isinstance(petTypeData, dict) else None
#         petTypeName = petTypeData.get('name') if isinstance(petTypeData, dict) else None

#         if not petTypeId:
#             return Response({'error': 'PetType id is required.'}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             petType = PetType.objects.get(id=petTypeId)
#         except PetType.DoesNotExist:
#             return Response({'error': 'Pet-Type not found.'}, status=status.HTTP_404_NOT_FOUND)
        
#         print('petType.name != petTypeName',petTypeName,petType.name != petTypeName)
#         # ✅ Update PetType name properly
#         if petTypeName and petType.name != petTypeName:
#             petType.name = petTypeName
#             petType.full_clean()   # optional but catches model validation errors
#             petType.save()

#         try:
#             petBreed = PetBreed.objects.get(petType=petType)
#         except PetBreed.DoesNotExist:
#             return Response({'error': 'Pet-breed not found for this PetType.'}, status=status.HTTP_404_NOT_FOUND)

#         # ✅ Replace the existing breeds
#         petBreed.breed = breed
#         petBreed.save()

#         serializer = PetBreedSerializer(petBreed)
#         return Response({
#             'results': serializer.data,
#             'message': 'Pet-breeds and Pet-Type updated successfully.',
#         }, status=status.HTTP_200_OK)
    
    
class UpdateDynamicPetBreedAPI(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]

    def post(self, request):
        petTypeData = request.data.get('petType')
        breeds = request.data.get('breed')

        if not petTypeData or not breeds:
            return Response({'error': 'Missing required fields.'}, status=status.HTTP_400_BAD_REQUEST)

        petTypeId = petTypeData.get('id') if isinstance(petTypeData, dict) else None
        petTypeName = petTypeData.get('name') if isinstance(petTypeData, dict) else None

        if not petTypeId:
            return Response({'error': 'PetType id is required.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            petType = PetType.objects.get(id=petTypeId)
        except PetType.DoesNotExist:
            return Response({'error': 'Pet-Type not found.'}, status=status.HTTP_404_NOT_FOUND)

        # ✅ Update PetType name
        if petTypeName and petType.name != petTypeName:
            petType.name = petTypeName
            petType.full_clean()
            petType.save()

        # ✅ Delete old breeds
        PetBreed.objects.filter(petType=petType).delete()

        # ✅ Prepare sanitized breed list
        new_breeds = []
        for item in breeds:
            if isinstance(item, dict):
                breed_name = item.get("breed")
            elif isinstance(item, str):
                breed_name = item
            else:
                continue

            if breed_name:
                breed_instance = PetBreed(petType=petType, breed=breed_name.strip())
                breed_instance.id = breed_instance.generate_custom_id()  # Manually assign ID
                new_breeds.append(breed_instance)

        # ✅ Bulk create with pre-generated IDs
        PetBreed.objects.bulk_create(new_breeds)

        # ✅ Return serialized response
        serialized = PetBreedSerializer(PetBreed.objects.filter(petType=petType), many=True)
        return Response({
            'results': serialized.data,
            'message': 'Pet-breeds and Pet-Type updated successfully.'
        }, status=status.HTTP_200_OK)



class DeleteDynamicPetBreedAPI(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    
    def post(self, request):
        petBreedId = request.query_params.get('id')
        try:
            petBreed = PetBreed.objects.get(pk=petBreedId)
        except PetBreed.DoesNotExist:
            return Response({'error': 'Error finding the PetType with this id'}, status=status.HTTP_400_BAD_REQUEST)
            
        petBreed.delete()
        return Response({'message': 'PetType deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)
    

class FetchBreedsByPetTypeAPI(APIView):
    permission_classes = [IsAuthenticatedOrSuperAdmin]
    def post(self, request):
        petTypeId = request.query_params.get('petType')

        if not petTypeId:
            return Response({'error': 'petType id is required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            petType = PetType.objects.get(id=petTypeId)
        except PetType.DoesNotExist:
            return Response({'error': 'PetType not found'}, status=status.HTTP_404_NOT_FOUND)

        breeds = PetBreed.objects.filter(petType=petType).first()  # Only one record holds multiple breeds
        serializer = PetBreedSerializer(breeds)
        return Response({
            'petType': PetTypeSerializer(petType).data,
            'breeds': serializer.data.get('breed', [])
        }, status=status.HTTP_200_OK)
    
