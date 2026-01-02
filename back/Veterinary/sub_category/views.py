from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response

from ServiceProvider.models import MainUser
from .serializers import (VetSubCategoryListSerializer)
from Veterinary.category.serializers import VetCategorySerializer
from Veterinary.models import VetSubCategoryList
from Veterinary.models import VetCategories



class AddNewVetSubCategoryListAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        sub_category_name = request.data.get('subcategoryName')
        category_id = request.data.get('category')
        mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
        # Retrieve the category based on category_id
        try:
            category = VetCategories.objects.get(id=category_id)
        except VetCategories.DoesNotExist:
            return Response({"error": "Category not found."}, status=status.HTTP_404_NOT_FOUND)

        # Validate if the subcategory already exists within the same category
        if VetSubCategoryList.objects.filter(subcategoryName=sub_category_name, category_id=category_id).exists():
            return Response(
                {"error": f"A subcategory with the name '{sub_category_name}' already exists in this category."},
                status=status.HTTP_400_BAD_REQUEST)

        serializer = VetSubCategoryListSerializer(data=request.data, context={'user': user})
        if serializer.is_valid():
            serializer.save()

            # Prepare the response data
            response_data = serializer.data
            category_serializer = VetCategorySerializer(category)
            response_data['categoryData'] = category_serializer.data

            return Response(response_data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# class UpdateNewSubCategoryListAPIView(APIView):
#     def post(self, request):
#         subcategory_id = request.data.get('subcategoryId')
#         category_id = request.data.get('categoryId')
#         subcategory_name = request.data.get('subcategoryName')
#
#
#         # Retrieve the subcategory by its ID
#         try:
#             subcategory = VetSubCategoryList.objects.get(pk=subcategory_id)
#         except VetSubCategoryList.DoesNotExist:
#             return Response({"error": "Subcategory ID not found."}, status=status.HTTP_404_NOT_FOUND)
#
#         # Retrieve the category by its ID
#         try:
#             category = VetCategories.objects.get(pk=category_id)
#         except VetCategories.DoesNotExist:
#             return Response({'error': 'Category ID not found.'}, status=status.HTTP_404_NOT_FOUND)
#
#         # Serialize the subcategory with the provided data and update it
#         serializer = VetSubCategoryListSerializer(subcategory, data=request.data, partial=True)
#         if serializer.is_valid():
#             serializer.save()
#
#             # Serialize the updated category to include in the response
#             category_serializer = VetCategorySerializer(category)
#             response_data = {
#                 "subcategory": serializer.data,
#                 "category": category_serializer.data,
#             }
#             return Response(response_data, status=status.HTTP_200_OK)
#
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class UpdateNewSubCategoryListAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        subcategory_id = request.data.get('subcategoryId')
        category_id = request.data.get('categoryId')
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
            subcategory = VetSubCategoryList.objects.get(pk=subcategory_id, user=user)
        except VetSubCategoryList.DoesNotExist:
            return Response({"error": "Subcategory ID not found."}, status=status.HTTP_404_NOT_FOUND)

        # Retrieve the category by its ID
        try:
            category = VetCategories.objects.get(pk=category_id, user=user)
        except VetCategories.DoesNotExist:
            return Response({'error': 'Category ID not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Prepare the data for the serializer, ensuring category is correctly referenced
        updated_data = {
            'subcategoryName': subcategory_name,
            'category': category_id,  # Explicitly setting the new category ID
            'status': request.data.get('status', subcategory.status),
            'subCategoryImage': request.FILES.get('subCategoryImage', None),  # Ensure image handling if relevant
        }

        # Serialize the subcategory with the provided data and update it
        serializer = VetSubCategoryListSerializer(subcategory, data=updated_data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save()

            # Serialize the updated category to include in the response
            category_serializer = VetCategorySerializer(category, context={'user': user})
            response_data = {
                "subcategory": serializer.data,
                "category": category_serializer.data,
            }
            return Response(response_data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteVeterinarySubCategoryAPIView(APIView):
    permission_classes=[AllowAny]
    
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
            subcategory = VetSubCategoryList.objects.get(pk=subcategory_id, category_id=category_id, user=user)
        except VetSubCategoryList.DoesNotExist:
            return Response({'message': 'Sub-category or Category not found.'}, status=status.HTTP_404_NOT_FOUND)

        subcategory.delete()
        return Response({'error': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class FetchAllNewSubCategoryListAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        mainUserId = request.query_params.get('userId')
        page = int(request.data.get('page', 1))  # Default to page 1
        page_size = int(request.data.get('page_size', -1))  # Default to unpaginated (-1)

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        # Fetch subcategories
        sub_categories = VetSubCategoryList.objects.filter(user=user).order_by('serial_number')
        serializer = VetSubCategoryListSerializer(sub_categories, many=True, context={'user': user})
        response_data = serializer.data

        # Helper function for fetching category data
        def attach_category_data(sub_categories_data):
            for sub_category in sub_categories_data:
                category_id = sub_category.get('category')
                if category_id:
                    try:
                        category = VetCategories.objects.get(pk=category_id, user=user)
                        category_serializer = VetCategorySerializer(category, context={'user': user})
                        sub_category.update({
                            'categoryData': category_serializer.data,
                            'categoryName': category_serializer.data.get('categoryName'),
                            'categoryImage': category_serializer.data.get('categoryImage'),
                            'categoryImage_size': category_serializer.data.get('categoryImage_size'),
                        })
                    except VetCategories.DoesNotExist:
                        sub_category['categoryData'] = None  # Set to None for missing categories
            return sub_categories_data

        # Handle unpaginated response
        if page_size == -1:
            response_data = attach_category_data(response_data)
            return Response({
                'sub_categories': response_data,
                'total_count': sub_categories.count(),
                'page': 1,
                'page_size': 1,
            }, status=status.HTTP_200_OK)

        # Paginate response
        paginator = Paginator(sub_categories, page_size)
        try:
            paginated_sub_categories = paginator.page(page)
        except PageNotAnInteger:
            paginated_sub_categories = paginator.page(1)
        except EmptyPage:
            paginated_sub_categories = paginator.page(paginator.num_pages)

        paginated_data = VetSubCategoryListSerializer(paginated_sub_categories, many=True, context={'user': user}).data
        paginated_data = attach_category_data(paginated_data)

        return Response({
            'sub_categories': paginated_data,
            'total_count': paginator.count,
            'page': page,
            'pages': paginator.num_pages,
        }, status=status.HTTP_200_OK)


class SwitchVeterinaryCategoryStatusAPIView(APIView):
    permission_classes=[AllowAny]
    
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
            sub_category = VetSubCategoryList.objects.get(pk=id, user=user)
        except VetSubCategoryList.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = VetSubCategoryListSerializer(sub_category, data=request.data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class FetchSubcategoriesByCategoryIdAPIView(APIView):
    permission_classes=[AllowAny]
    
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
        subcategories = VetSubCategoryList.objects.filter(category=category_id, user=user)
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
                category = VetCategories.objects.get(pk=sub_category.category_id, user=user)
                category_serializer = VetCategorySerializer(category, context={'user': user})
                sub_category_data['categoryData'] = category_serializer.data
                sub_category_data['categoryName'] = category_serializer.data.get('categoryName')
                sub_category_data['categoryImage'] = category_serializer.data.get('categoryImage')
                sub_category_data['categoryImage_size'] = category_serializer.data.get('categoryImage_size')
            except VetCategories.DoesNotExist:
                sub_category_data['categoryData'] = 'Category not found.'

            response_data.append(sub_category_data)

        return Response({'subcategories': response_data}, status=status.HTTP_200_OK)


class FilterAllSubCategoriesAPIView(APIView):
    permission_classes=[AllowAny]
    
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
        filters = Q(category=category_id) & Q(category__services=service_id)

        if category_name:
            filters &= Q(category__categoryName=category_name)
        if subcategory_id:
            filters &= Q(id=subcategory_id)
        if status_filter is not None:  # Status can be False, hence checking for None
            filters &= Q(status=status_filter)

        subcategories = VetSubCategoryList.objects.filter(user=user).order_by('serial_number')

        # Fetch the category data based on the category_id
        try:
            category = VetCategories.objects.get(id=category_id, user=user)
        except VetCategories.DoesNotExist:
            return Response({'error': 'Category not found'}, status=status.HTTP_404_NOT_FOUND)

        category_serializer = VetCategorySerializer(category, context={'user': user})
        category_data = category_serializer.data

        subcategory_data = []
        for subcategory in subcategories:
            subcategory_dict = VetSubCategoryListSerializer(subcategory, context={'user': user}).data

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

# class UpdateVeterinaryCategoryAPIView(APIView):
#     def post(self, request):
#         id = request.query_params.get('id')
#         category_choice_id = request.data.get('categoryChoiceId')
#         try:
#             category = VeterinaryCategoryList.objects.get(pk=id)
#         except VeterinaryCategoryList.DoesNotExist:
#             return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
#
#         # Ensure categoryChoices is a list
#         category_choices_str = request.data.get('categoryChoices', [])
#         if isinstance(category_choices_str, str):
#             category_choices_str = category_choices_str.split(',')
#
#         category_choices_pks = []
#
#         for choice in category_choices_str:
#             try:
#                 category_choice_instance = VeterinaryCategoryChoice.objects.get(display=choice)
#                 category_choices_pks.append(category_choice_instance.pk)
#             except VeterinaryCategoryChoice.DoesNotExist:
#                 pass
#
#         # Retrieve the categoryChoiceData instance
#         category_choice_data = None
#         if category_choice_id:
#             try:
#                 category_choice_data = VeterinaryCategoryChoice.objects.get(pk=category_choice_id)
#             except VeterinaryCategoryChoice.DoesNotExist:
#                 print(f'CategoryChoice not found: {category_choice_id}')
#
#         # Update the request data with the PKs
#         mutable_data = request.data.copy()
#         mutable_data.setlist('categoryChoices', category_choices_pks)
#
#         serializer = VeterinaryCategoryListSerializer(category, data=mutable_data, partial=True)
#         if serializer.is_valid():
#             # If category_choice_data exists, serialize it
#             category_choice_data_response = None
#             if category_choice_data:
#                 category_choice_data_response = VeterinaryCategoryChoiceSerializer(category_choice_data).data
#             serializer.save()
#             return Response({'categoryData': serializer.data,
#                              'categoryChoiceData': category_choice_data_response}, status=status.HTTP_200_OK)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# class DeleteVeterinaryCategoryAPIView(APIView):
#     def post(self, request):
#         id = request.data.get('id')
#         try:
#             category = VeterinaryCategoryList.objects.get(pk=id)
#         except VeterinaryCategoryList.DoesNotExist:
#             return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
#
#         category.delete()
#         return Response({'error': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


# class FetchAllVeterinaryCategoryAPIView(APIView):
#     def post(self, request):
#         categories = VeterinaryCategoryList.objects.all().order_by('-createdAt')
#         serializer = VeterinaryCategoryListSerializer(categories, many=True)
#         response_data = serializer.data
#
#         for category in response_data:
#             categoryChoice_Id = category.get('categoryChoiceId')
#             if categoryChoice_Id:
#                 try:
#                     categoryChoices = VeterinaryCategoryChoice.objects.get(pk=categoryChoice_Id)
#                     categoryChoiceSerializer = VeterinaryCategoryChoiceSerializer(categoryChoices)
#                     category['categoryChoiceData'] = categoryChoiceSerializer.data
#                 except VeterinaryCategoryChoice.DoesNotExist:
#                     category['categoryChoiceData'] = 'Category Choice not found.'
#         return Response(response_data, status=status.HTTP_200_OK)
#
#
# class FetchVeterinaryCategoryByIdAPIView(APIView):
#     permission_classes = [AllowAny]  # Adjust permissions as needed
#
#     def post(self, request):
#         # Expect 'id' to be provided in the request data for POST requests
#         category_id = request.query_params.get('id')
#
#         if category_id is None:
#             return Response({'error': 'ID not provided.'}, status=status.HTTP_400_BAD_REQUEST)
#
#         try:
#             facility = VeterinaryCategoryList.objects.get(pk=category_id)
#         except VeterinaryCategoryList.DoesNotExist:
#             return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
#
#         serializer = VeterinaryCategoryListSerializer(facility)
#         return Response(serializer.data, status=status.HTTP_200_OK)
#
#
# class SwitchVeterinaryCategoryStatusAPIView(APIView):
#     def post(self, request):
#         id = request.data.get('id')
#         categoryStatus = request.data.get('status')
#
#         try:
#             category = VeterinaryCategoryList.objects.get(pk=id)
#         except VeterinaryCategoryList.DoesNotExist:
#             return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
#
#         serializer = VeterinaryCategoryListSerializer(category, data=request.data, partial=True)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_200_OK)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ----------------------------------------------------------------------------------------------------------------------
