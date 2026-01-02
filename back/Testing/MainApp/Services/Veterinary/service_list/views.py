from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import VetServiceListSerializer
from MainApp.models import NewVetServiceList, AllCategories, VetSubCategoryList
from ..category_list.serializers import AllCategoriesSerializer, VetSubCategoryListSerializer


# class AddVeterinaryServiceAPIView(APIView):
#     def post(self, request):
#         serializer = VeterinaryServiceListSerializer(data=request.data)
#         if serializer.is_valid():
#             veterinary_service = serializer.save()
#             # Retrieve the category based on categoryChoiceId
#             category_id = serializer.validated_data['categoryChoiceId'].id
#             category = VeterinaryCategoryChoice.objects.get(id=category_id)
#             category_data = {
#                 'id': category.id,
#                 'name': category.name,
#                 'display': category.display,
#                 # 'description': category.description,  # Add any other fields as necessary
#             }
#
#             # Construct response data
#             response_data = {
#                 'facilityData': serializer.data,
#                 'categoryData': category_data,
#             }
#             return Response(response_data, status=status.HTTP_201_CREATED)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# class UpdateVeterinaryServiceAPIView(APIView):
#     def post(self, request):
#         id = request.query_params.get('id')
#         try:
#             facility = VeterinaryServiceList.objects.get(pk=id)
#         except VeterinaryServiceList.DoesNotExist:
#             return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
#
#         serializer = VeterinaryServiceListSerializer(facility, data=request.data, partial=True)
#         if serializer.is_valid():
#             category_choice = serializer.validated_data.get('categoryChoiceId')
#             facility.categoryChoiceId = category_choice
#             facility.save()
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_200_OK)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# class DeleteVeterinaryServiceAPIView(APIView):
#     def post(self, request):
#         id = request.data.get('id')
#         try:
#             facility = VeterinaryServiceList.objects.get(pk=id)
#         except VeterinaryServiceList.DoesNotExist:
#             return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
#
#         facility.delete()
#         return Response({'detail': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


# class FetchAllVeterinaryServicesAPIView(APIView):
#     def post(self, request):
#         facilities = VeterinaryServiceList.objects.all().order_by('-createdAt')
#         serializer = VeterinaryServiceListSerializer(facilities, many=True)
#         return Response(serializer.data, status=status.HTTP_200_OK)

# class FetchAllVeterinaryServicesAPIView(APIView):
#     def post(self, request):
#         facilities = VeterinaryServiceList.objects.all().order_by('-createdAt')
#         response_data = []
#
#         for facility in facilities:
#             facility_data = VeterinaryServiceListSerializer(facility).data
#
#             # Retrieve the category details
#             category = VeterinaryCategoryChoice.objects.get(id=facility.categoryChoiceId.id)
#             category_data = VeterinaryCategoryChoiceSerializer(category).data
#
#             # Add category data to the facility data
#             facility_data['categoryData'] = category_data
#
#             response_data.append(facility_data)
#
#         return Response(response_data, status=status.HTTP_200_OK)


# class FetchVeterinaryServiceByIdAPIView(APIView):
#     permission_classes = [AllowAny]  # Adjust permissions as needed
#
#     def post(self, request):
#         # Expect 'id' to be provided in the request data for POST requests
#         facility_id = request.query_params.get('id')
#
#         if facility_id is None:
#             return Response({'detail': 'ID not provided.'}, status=status.HTTP_400_BAD_REQUEST)
#
#         try:
#             facility = VeterinaryServiceList.objects.get(pk=facility_id)
#         except VeterinaryServiceList.DoesNotExist:
#             return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
#
#         serializer = VeterinaryServiceListSerializer(facility)
#         return Response(serializer.data, status=status.HTTP_200_OK)


# class SwitchVeterinaryServiceStatusAPIView(APIView):
#     def post(self, request):
#         id = request.data.get('id')
#         facilityStatus = request.data.get('status')
#
#         try:
#             facility = VeterinaryServiceList.objects.get(pk=id)
#         except VeterinaryServiceList.DoesNotExist:
#             return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
#
#         serializer = VeterinaryServiceListSerializer(facility, data=request.data, partial=True)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_200_OK)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# class VeterinaryServiceListViewSet(viewsets.ModelViewSet):
#     queryset = VeterinaryServiceList.objects.all()
#     serializer_class = VeterinaryServiceListSerializer
#
#     def update(self, request, *args, **kwargs):
#         partial = kwargs.pop('partial', False)
#         instance = self.get_object()
#         serializer = self.get_serializer(instance, data=request.data, partial=partial)
#         serializer.is_valid(raise_exception=True)
#         self.perform_update(serializer)
#
#         return Response(serializer.data, status=status.HTTP_200_OK)
#
#     def perform_update(self, serializer):
#         # Custom logic can be added here if needed
#         serializer.save()




# ----------------------------------------------------------------------------------------------------------------------

class AddVetServiceAPIView(APIView):
    def post(self, request):
        serializer = VetServiceListSerializer(data=request.data)

        if serializer.is_valid():
            service_name = serializer.validated_data['serviceName']
            category_id = serializer.validated_data['category'].id
            subcategory_id = serializer.validated_data['subcategory'].id

            # Check if a service with the same name already exists for the selected category and subcategory
            if NewVetServiceList.objects.filter(serviceName=service_name, category=category_id,
                                                subcategory=subcategory_id).exists():
                return Response(
                    {'error': 'A service with this name already exists for the selected category and subcategory.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Retrieve the category and subcategory based on the validated data
            try:
                category = AllCategories.objects.get(id=category_id)
                subcategory = VetSubCategoryList.objects.get(id=subcategory_id)
            except (AllCategories.DoesNotExist, VetSubCategoryList.DoesNotExist):
                return Response(
                    {'error': 'Category or Subcategory not found.'},
                    status=status.HTTP_404_NOT_FOUND
                )

            # Save the veterinary service
            veterinary_service = serializer.save()

            # Serialize the entire category and subcategory data
            category_serializer = AllCategoriesSerializer(category)
            subcategory_serializer = VetSubCategoryListSerializer(subcategory)

            # Include the serialized category and subcategory data in the response
            response_data = serializer.data
            response_data['categoryData'] = category_serializer.data
            response_data['subcategoryData'] = subcategory_serializer.data

            return Response(response_data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateVetServiceAPIView(APIView):
    def post(self, request):
        # Extract IDs from query parameters
        facility_id = request.query_params.get('id')
        category_id = request.data.get('categoryId')
        subcategory_id = request.data.get('subcategoryId')
        # Validate presence of required IDs
        if not facility_id:
            return Response({'error': 'Facility ID is required.'}, status=status.HTTP_400_BAD_REQUEST)
        if not category_id:
            return Response({'error': 'Category ID is required.'}, status=status.HTTP_400_BAD_REQUEST)
        if not subcategory_id:
            return Response({'error': 'Sub-category ID is required.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Retrieve the facility instance
            facility = NewVetServiceList.objects.get(pk=facility_id)
        except NewVetServiceList.DoesNotExist:
            return Response({'detail': 'Facility not found.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            # Retrieve the category and subcategory instances
            category = AllCategories.objects.get(id=category_id)
            subcategory = VetSubCategoryList.objects.get(id=subcategory_id)
        except (AllCategories.DoesNotExist, VetSubCategoryList.DoesNotExist):
            return Response({'error': 'Category or Subcategory not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Pass the existing facility instance and the request data to the serializer
        serializer = VetServiceListSerializer(facility, data=request.data, partial=True)

        if serializer.is_valid():
            # Save the validated data, including the updated category and subcategory
            facility.category = category
            facility.subcategory = subcategory
            facility = serializer.save()

            # Serialize the updated category and subcategory data
            category_serializer = AllCategoriesSerializer(category)
            subcategory_serializer = VetSubCategoryListSerializer(subcategory)

            # Prepare and return the response
            return Response({
                'facilityData': serializer.data,
                'categoryData': category_serializer.data,
                'subcategoryData': subcategory_serializer.data,
            }, status=status.HTTP_200_OK)

        # Return any validation errors
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteVetServiceAPIView(APIView):
    def post(self, request):
        id = request.query_params.get('id')
        try:
            facility = NewVetServiceList.objects.get(pk=id)
        except NewVetServiceList.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        facility.delete()
        return Response({'detail': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class FetchAllVetServiceFacilityListAPIView(APIView):
    def post(self, request):
        facilities = NewVetServiceList.objects.all().order_by('-createdAt')
        serializer = VetServiceListSerializer(facilities, many=True)
        response_data = serializer.data

        for facility in response_data:
            category_id = facility.get('category')
            # logger.info(f"Fetching category data for ID: {category_id}")
            if category_id:
                try:
                    category = AllCategories.objects.get(pk=category_id)
                    category_serializer = AllCategoriesSerializer(category)
                    # Add specific fields from the category serializer without overwriting the subcategory's id
                    facility['categoryData'] = category_serializer.data
                    facility['categoryName'] = category_serializer.data.get('categoryName')
                    facility['categoryImage'] = category_serializer.data.get('categoryImage')
                    facility['categoryImage_size'] = category_serializer.data.get('categoryImage_size')
                except AllCategories.DoesNotExist:
                    facility['categoryData'] = 'Category not found.'

        for facility in response_data:
            subcategory_id = facility.get('subcategory')
            if subcategory_id:
                try:
                    subcategory = VetSubCategoryList.objects.get(pk=subcategory_id)
                    subcategory_serializer = VetSubCategoryListSerializer(subcategory)

                    facility['subcategoryData'] = subcategory_serializer.data
                    facility['subcategoryName'] = subcategory_serializer.data.get('subcategoryName')
                    facility['subCategoryImage'] = subcategory_serializer.data.get('subCategoryImage')
                    facility['subCategoryImage_size'] = subcategory_serializer.data.get('subCategoryImage_size')
                except VetSubCategoryList.DoesNotExist:
                    facility['subcategoryData'] = 'Sub-category Not Found'
        return Response(response_data, status=status.HTTP_200_OK)


class SwitchVetServiceStatusAPIView(APIView):
    def post(self, request):
        id = request.data.get('id')
        facilityStatus = request.data.get('status')

        try:
            facility = NewVetServiceList.objects.get(pk=id)
        except NewVetServiceList.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = VetServiceListSerializer(facility, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateVeterinaryServiceStaffAPIView(APIView):
    def post(self, request, format=None):
        pk = request.query_params.get('pk')
        if not pk:
            return Response({"detail": "pk is required in query parameters."}, status=status.HTTP_400_BAD_REQUEST)

        veterinary_service = NewVetServiceList.objects.get(pk=pk)
        serializer = VetServiceListSerializer(veterinary_service, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)