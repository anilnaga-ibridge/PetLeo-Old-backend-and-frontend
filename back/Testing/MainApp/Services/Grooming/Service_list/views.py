from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework import status, viewsets
from rest_framework.response import Response
from .serializers import GroomingServiceListSerializer, GroomingSubCategoryListSerializer
from MainApp.models import GroomingServiceList, GroomingSubCategoryList, AllCategories
from ..Category_list.serializers import AllCategoriesSerializer


class AddGroomingServiceAPIView(APIView):
    def post(self, request):
        serializer = GroomingServiceListSerializer(data=request.data)

        if serializer.is_valid():
            service_name = serializer.validated_data['serviceName']
            category_id = serializer.validated_data['groomingCategory'].id
            # subcategory_id = serializer.validated_data['subcategory'].id

            # Check if a service with the same name already exists for the selected category and subcategory
            if GroomingServiceList.objects.filter(
                    serviceName=service_name,
                    groomingCategory=category_id,
                    # subcategory=subcategory_id
            ).exists():
                return Response(
                    {'error': 'A service with this name already exists for the selected category and subcategory.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Retrieve the category and subcategory based on the validated data
            try:
                category = AllCategories.objects.get(id=category_id)
            except (AllCategories.DoesNotExist, GroomingSubCategoryList.DoesNotExist):
                return Response(
                    {'error': 'Category or Subcategory not found.'},
                    status=status.HTTP_404_NOT_FOUND
                )

            subcategories = GroomingSubCategoryList.objects.filter(groomingCategory=category)
            subcategory_serializer = GroomingSubCategoryListSerializer(subcategories, many=True)

            # Save the grooming service
            grooming_service = serializer.save()

            # Serialize the entire category and subcategory data
            category_serializer = AllCategoriesSerializer(category)

            # Include the serialized category and subcategory data in the response
            response_data = serializer.data
            response_data['categoryData'] = category_serializer.data
            response_data['subcategoryData'] = subcategory_serializer.data

            return Response(response_data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateGroomingServiceAPIView(APIView):
    def post(self, request):
        id = request.query_params.get('id')

        # Fetch the grooming service facility using the provided ID
        try:
            facility = GroomingServiceList.objects.get(pk=id)
        except GroomingServiceList.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Initialize the serializer with the existing facility data and request data for updates
        serializer = GroomingServiceListSerializer(facility, data=request.data, partial=True)

        if serializer.is_valid():
            # Fetch the category from validated data, if provided
            category = serializer.validated_data.get('groomingCategory', facility.groomingCategory)

            # Fetch the category object to ensure it exists
            try:
                category_instance = AllCategories.objects.get(id=category.id)
            except AllCategories.DoesNotExist:
                return Response({'error': 'Category not found.'}, status=status.HTTP_404_NOT_FOUND)

            # Fetch related subcategories based on the selected category
            subcategories = GroomingSubCategoryList.objects.filter(groomingCategory=category_instance)
            subcategory_serializer = GroomingSubCategoryListSerializer(subcategories, many=True)

            # Serialize the category data
            category_serializer = AllCategoriesSerializer(category_instance)
            # Update and save the facility with the validated data
            serializer.save(groomingCategory=category_instance)
            # Include the serialized category and subcategory data in the response
            response_data = serializer.data
            response_data['categoryData'] = category_serializer.data
            response_data['subcategoryData'] = subcategory_serializer.data

            return Response(response_data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteGroomingServiceAPIView(APIView):
    def post(self, request):
        id = request.query_params.get('id')
        try:
            facility = GroomingServiceList.objects.get(pk=id)
        except GroomingServiceList.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        facility.delete()
        return Response({'detail': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class FetchAllGroomingServicesAPIView(APIView):
    def post(self, request):
        # Retrieve all grooming service facilities ordered by creation date
        facilities = GroomingServiceList.objects.all().order_by('-createdAt')
        response_data = []

        for facility in facilities:
            # Serialize each grooming service facility
            facility_data = GroomingServiceListSerializer(facility).data

            try:
                # Retrieve the category associated with the grooming service
                category = facility.groomingCategory
                category_data = AllCategoriesSerializer(category).data

                # Fetch the subcategories related to the category
                subcategories = GroomingSubCategoryList.objects.filter(groomingCategory=category)
                subcategory_data = GroomingSubCategoryListSerializer(subcategories, many=True).data

                # Add category and subcategory data to the facility data
                category_data['subcategories'] = subcategory_data
                facility_data['categoryData'] = category_data
            except AllCategories.DoesNotExist:
                # Handle cases where the category might not be found
                facility_data['categoryData'] = None

            # Append the combined data to the response
            response_data.append(facility_data)

        return Response(response_data, status=status.HTTP_200_OK)


class FetchGroomingServiceByIdAPIView(APIView):
    permission_classes = [AllowAny]  # Adjust permissions as needed

    def post(self, request):
        # Expect 'id' to be provided in the request query parameters for POST requests
        facility_id = request.query_params.get('id')

        if not facility_id:
            return Response({'detail': 'ID not provided.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Fetch the grooming service by its primary key
            facility = GroomingServiceList.objects.get(pk=facility_id)
        except GroomingServiceList.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Serialize the grooming service
        facility_data = GroomingServiceListSerializer(facility).data

        # Fetch the related category and subcategories if they exist
        try:
            category = facility.groomingCategory
            category_data = AllCategoriesSerializer(category).data

            # Fetch subcategories related to the category
            subcategories = GroomingSubCategoryList.objects.filter(groomingCategory=category)
            subcategory_data = GroomingSubCategoryListSerializer(subcategories, many=True).data

            # Include subcategory data within category data
            category_data['subcategories'] = subcategory_data
            facility_data['categoryData'] = category_data
        except AllCategories.DoesNotExist:
            # Handle if the category is not found
            facility_data['categoryData'] = None

        return Response(facility_data, status=status.HTTP_200_OK)


class SwitchGroomingServiceStatusAPIView(APIView):
    def post(self, request):
        # Extracting the 'id' and 'status' from the request data
        facility_id = request.data.get('id')
        facility_status = request.data.get('status')

        if not facility_id:
            return Response({'detail': 'ID not provided.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Fetch the grooming service by its primary key
            facility = GroomingServiceList.objects.get(pk=facility_id)
        except GroomingServiceList.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Updating the status of the facility
        if facility_status is not None:
            facility.status = facility_status
            facility.save(update_fields=['status'])

            # Serialize the updated facility to return the latest state
            serializer = GroomingServiceListSerializer(facility)
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            return Response({'detail': 'Status not provided.'}, status=status.HTTP_400_BAD_REQUEST)


class UpdateGroomingServiceStaffAPIView(APIView):
    def post(self, request, format=None):
        # Get the primary key from query parameters
        pk = request.query_params.get('pk')
        if not pk:
            return Response({"detail": "pk is required in query parameters."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Retrieve the GroomingServiceList object by pk
            grooming_service = GroomingServiceList.objects.get(pk=pk)
        except GroomingServiceList.DoesNotExist:
            return Response({"detail": "Grooming service not found."}, status=status.HTTP_404_NOT_FOUND)

        # Initialize the serializer with the partial update data
        serializer = GroomingServiceListSerializer(grooming_service, data=request.data, partial=True)

        # Validate and save the data if it's valid
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        # Return errors if the serializer is invalid
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)