from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response

from ServiceProvider.models import MainUser
from .serializers import GroomingSubCategoryListSerializer
from Grooming.category.serializers import GroomingCategorySerializer
from Grooming.models import GroomingSubCategoryList
from Grooming.models import Categories


class AddGroomingSubCategoryAPIView(APIView):
    def post(self, request):
        sub_category_name = request.data.get('subcategoryName')
        category_id = request.data.get('groomingCategory')
        mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
        # Retrieve the category based on category_id
        try:
            category = Categories.objects.get(id=category_id, user=user)
        except Categories.DoesNotExist:
            return Response({"error": "Category not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = GroomingSubCategoryListSerializer(data=request.data, context={'user': user})
        if serializer.is_valid():
            serializer.save()

            # Prepare the response data
            response_data = serializer.data
            category_serializer = GroomingCategorySerializer(category, context={'user': user})
            response_data['categoryData'] = category_serializer.data

            return Response(response_data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateGroomingSubCategoryListAPIView(APIView):
    def post(self, request):
        subcategory_id = request.data.get('subcategoryId')
        category_id = request.data.get('groomingCategory')
        subcategory_name = request.data.get('subcategoryName')
        mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        # Retrieve the subcategory by its ID
        try:
            subcategory = GroomingSubCategoryList.objects.get(pk=subcategory_id, user=user)
        except GroomingSubCategoryList.DoesNotExist:
            return Response({"error": "Subcategory ID not found."}, status=status.HTTP_404_NOT_FOUND)

        # Retrieve the category by its ID
        try:
            category = Categories.objects.get(pk=category_id, user=user)
        except Categories.DoesNotExist:
            return Response({'error': 'Category ID not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Update fields selectively, especially for the file field
        updated_data = {
            'subcategoryName': subcategory_name,
            'category': category_id,
            'status': request.data.get('status', subcategory.status),
        }

        if request.FILES.get('subCategoryImage'):  # Update only if a new file is uploaded
            updated_data['subCategoryImage'] = request.FILES.get('subCategoryImage')

        # Serialize the subcategory with the provided data and update it
        serializer = GroomingSubCategoryListSerializer(subcategory, data=updated_data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save()

            # Serialize the updated category to include in the response
            category_serializer = GroomingCategorySerializer(category, context={'user': user})
            response_data = {
                "subcategory": serializer.data,
                "category": category_serializer.data,
            }
            return Response(response_data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteGroomingSubCategoryAPIView(APIView):
    def post(self, request):
        category_id = request.query_params.get('categoryId')
        subcategory_id = request.data.get('subcategoryId')
        mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        if not category_id:
            return Response({'error': 'Category ID not found.'}, status=status.HTTP_404_NOT_FOUND)
        if not subcategory_id:
            return Response({'error': 'Subcategory ID not found.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            subcategory = GroomingSubCategoryList.objects.get(pk=subcategory_id, groomingCategory=category_id, user=user)
        except GroomingSubCategoryList.DoesNotExist:
            return Response({'message': 'Sub-category or Category not found.'}, status=status.HTTP_404_NOT_FOUND)

        subcategory.delete()
        return Response({'error': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class FetchAllGroomingSubCategoryListAPIView(APIView):
    def post(self, request):
        mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
        sub_categories = GroomingSubCategoryList.objects.filter(user=user).order_by('serial_number')
        serializer = GroomingSubCategoryListSerializer(sub_categories, many=True, context={'user': user})

        response_data = serializer.data
        for sub_category in response_data:
            category_id = sub_category.get('groomingCategory')
            # logger.info(f"Fetching category data for ID: {category_id}")
            if category_id:
                try:
                    category = Categories.objects.get(pk=category_id, user=user)
                    category_serializer = GroomingCategorySerializer(category, context={'user': user})
                    # Add specific fields from the category serializer without overwriting the subcategory's id
                    sub_category['categoryData'] = category_serializer.data
                    sub_category['categoryName'] = category_serializer.data.get('categoryName')
                    sub_category['categoryImage'] = category_serializer.data.get('categoryImage')
                    sub_category['categoryImage_size'] = category_serializer.data.get('categoryImage_size')
                except Categories.DoesNotExist:
                    sub_category['categoryData'] = 'Category not found.'

        return Response(response_data, status=status.HTTP_200_OK)


class FetchGroomingSubcategoriesByCategoryIdAPIView(APIView):
    def post(self, request):
        # Retrieve the category ID from the query parameters
        category_id = request.query_params.get('category')
        mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
        if not category_id:
            return Response({'error': 'Category ID in params is required.'}, status=status.HTTP_404_NOT_FOUND)

        # Fetch all subcategories with the provided category ID
        subcategories = GroomingSubCategoryList.objects.filter(groomingCategory=category_id, user=user)
        if not subcategories.exists():
            return Response({'error': 'No subcategories found for the provided category ID.'},
                            status=status.HTTP_404_NOT_FOUND)

        response_data = []

        # Iterate through each subcategory and fetch related category data
        for sub_category in subcategories:
            sub_category_data = {
                'id': sub_category.id,
                'subcategoryName': sub_category.subcategoryName,  # Ensure this field matches your model's field name
                'category': sub_category.category_id,
                'subCategoryImage': sub_category.subCategoryImage.url if sub_category.subCategoryImage else None,
                'subCategoryImage_size': sub_category.subCategoryImage_size,
                'status': sub_category.status,
                'createdAt': sub_category.createdAt,
                'updatedAt': sub_category.updatedAt,
            }

            try:
                # Fetch and serialize category data
                category = Categories.objects.get(pk=sub_category.category_id, user=user)
                category_serializer = GroomingCategorySerializer(category)
                sub_category_data['categoryData'] = category_serializer.data
                sub_category_data['categoryName'] = category_serializer.data.get('categoryName')
                sub_category_data['categoryImage'] = category_serializer.data.get('categoryImage')
                sub_category_data['categoryImage_size'] = category_serializer.data.get('categoryImage_size')
            except Categories.DoesNotExist:
                sub_category_data['categoryData'] = 'Category not found.'

            response_data.append(sub_category_data)

        return Response({'subcategories': response_data}, status=status.HTTP_200_OK)


class SwitchGroomingCategoryStatusAPIView(APIView):
    def post(self, request):
        id = request.data.get('id')
        subCategoryStatus = request.data.get('status')
        mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            sub_category = GroomingSubCategoryList.objects.get(pk=id, user=user)
        except GroomingSubCategoryList.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = GroomingSubCategoryListSerializer(sub_category, data=request.data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class FilterGroomingAllSubCategoriesAPIView(APIView):
    def post(self, request):
        category_id = request.query_params.get('categoryId')
        service_id = request.data.get('services')
        mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
        if not category_id:
            return Response({'error': 'Category ID not found'}, status=status.HTTP_400_BAD_REQUEST)
        if not service_id:
            return Response({'error': 'Service ID not found'}, status=status.HTTP_400_BAD_REQUEST)

        category_name = request.data.get('categoryName')
        subcategory_id = request.data.get('id')
        status_filter = request.data.get('status')
        page_size = int(request.data.get('page_size', 10))
        page = int(request.data.get('page', 1))

        # Filtering by category ID and the service associated with that category
        filters = Q(groomingCategory=category_id) & Q(groomingCategory__services=service_id)

        if category_name:
            filters &= Q(groomingCategory__categoryName=category_name)
        if subcategory_id:
            filters &= Q(id=subcategory_id)
        if status_filter is not None:  # Status can be False, hence checking for None
            filters &= Q(status=status_filter)

        subcategories = GroomingSubCategoryList.objects.filter(user=user).order_by('id')

        # Fetch the category data based on the category_id
        try:
            category = Categories.objects.get(id=category_id, user=user)
        except Categories.DoesNotExist:
            return Response({'error': 'Category not found'}, status=status.HTTP_404_NOT_FOUND)

        category_serializer = GroomingCategorySerializer(category, context={'user': user})
        category_data = category_serializer.data

        subcategory_data = []
        for subcategory in subcategories:
            subcategory_dict = GroomingSubCategoryListSerializer(subcategory).data

            # Embed category data within each subcategory's response
            subcategory_dict['categoryData'] = category_data
            subcategory_dict['categoryName'] = category_data['categoryName']
            subcategory_dict['categoryImage'] = category_data['categoryImage']
            subcategory_dict['categoryImage_size'] = category_data['categoryImage_size']
            subcategory_data.append(subcategory_dict)

        # Handle pagination
        if page_size == -1:
            return Response({
                'filteredData': subcategory_data,
                'total_count': subcategories.count(),
                'page': 1,
                'pages': 1
            }, status=status.HTTP_200_OK)

        paginator = Paginator(subcategory_data, page_size)
        total_count = paginator.count
        try:
            paginated_subcategories = paginator.page(page)
        except PageNotAnInteger:
            paginated_subcategories = paginator.page(1)
        except EmptyPage:
            paginated_subcategories = paginator.page(paginator.num_pages)

        return Response({
            'filteredData': paginated_subcategories.object_list,
            'total_count': total_count,
            'page': paginated_subcategories.number,
            'pages': paginator.num_pages
        }, status=status.HTTP_200_OK)


# class UpdateGroomingCategoryAPIView(APIView):
#     def post(self, request):
#         id = request.query_params.get('id')
#         try:
#             facility = GroomingCategoryList.objects.get(pk=id)
#         except GroomingCategoryList.DoesNotExist:
#             return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
#
#         serializer = GroomingCategoryListSerializer(facility, data=request.data, partial=True)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_200_OK)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# class UpdateGroomingSubCategoryListAPIView(APIView):
#     def post(self, request):
#         print('request.data', request.data)
#         subcategory_id = request.data.get('subcategoryId')
#         category_id = request.data.get('groomingCategory')
#         subcategory_name = request.data.get('subcategoryName')
#         mainUserId = request.query_params.get('userId')
#         print('subcategory_id, category_id, subcategory_name, mainUserId', subcategory_id, category_id, subcategory_name, mainUserId)
#
#         if not mainUserId:
#             return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)
#
#         try:
#             user = MainUser.objects.get(id=mainUserId)
#         except MainUser.DoesNotExist:
#             return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
#
#         # Retrieve the subcategory by its ID
#         try:
#             subcategory = GroomingSubCategoryList.objects.get(pk=subcategory_id)
#         except GroomingSubCategoryList.DoesNotExist:
#             return Response({"error": "Subcategory ID not found."}, status=status.HTTP_404_NOT_FOUND)
#
#         # Retrieve the category by its ID
#         try:
#             category = Categories.objects.get(pk=category_id)
#         except Categories.DoesNotExist:
#             return Response({'error': 'Category ID not found.'}, status=status.HTTP_404_NOT_FOUND)
#
#         # Prepare the data for the serializer, ensuring category is correctly referenced
#         updated_data = {
#             'subcategoryName': subcategory_name,
#             'category': category_id,  # Explicitly setting the new category ID
#             'status': request.data.get('status', subcategory.status),
#             'subCategoryImage': request.FILES.get('subCategoryImage', None),  # Ensure image handling if relevant
#         }
#
#         # Serialize the subcategory with the provided data and update it
#         serializer = GroomingSubCategoryListSerializer(subcategory, data=updated_data, partial=True, context={'user': user})
#         print('serializer', serializer)
#         print('serializer', serializer.is_valid())
#         print('serializer', serializer.errors)
#         if serializer.is_valid():
#             serializer.save()
#
#             # Serialize the updated category to include in the response
#             category_serializer = GroomingCategorySerializer(category)
#             response_data = {
#                 "subcategory": serializer.data,
#                 "category": category_serializer.data,
#             }
#             return Response(response_data, status=status.HTTP_200_OK)
#
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)