from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response

from ServiceProvider.models import MainUser
from .serializers import GroomingCategorySerializer
from Grooming.models import Categories
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed


class AddGroomingCategoryAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            mainUserId = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)
        # mainUserId = request.query_params.get('userId')
        categoryName = request.data.get('categoryName')

        # Validate presence of query parameters and request data
        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        if not categoryName:
            return Response({'error': 'Category Name is required.'}, status=status.HTTP_400_BAD_REQUEST)

        # Check if the category name already exists
        if Categories.objects.filter(user=mainUserId, categoryName=categoryName).exists():
            return Response({'error': 'Category Name already exists. Please choose a different name.'},
                            status=status.HTTP_400_BAD_REQUEST)

        # Check if the user exists
        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        # Serialize the data
        serializer = GroomingCategorySerializer(data=request.data, context={'user': user})

        # Validate and save
        if serializer.is_valid():
            serializer.save(user=user)  # Pass the user explicitly if required in save logic
            return Response({
                'categoryData': serializer.data,
            }, status=status.HTTP_201_CREATED)

        # Return validation errors
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateGroomingCategoryAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        # Fetch the ID from the query parameters
        id = request.query_params.get('id')
        category_name = request.data.get('categoryName')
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
        if not id:
            return Response({'error': 'ID parameter is required.'}, status=status.HTTP_400_BAD_REQUEST)

        if Categories.objects.filter(categoryName=category_name, user=user).exclude(pk=id).exists():
                return Response({"error": f"A category with the name '{category_name}' already exists."},
                                status=status.HTTP_400_BAD_REQUEST)

        try:
            # Attempt to retrieve the category with the provided ID
            category = Categories.objects.get(pk=id, user=user)
        except Categories.DoesNotExist:
            # Return a 404 error if the category is not found
            return Response({'error': 'Category not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Initialize the serializer with the existing category instance
        serializer = GroomingCategorySerializer(category, data=request.data, partial=True, context={'user': user})

        # Check if the serializer is valid and save the updated instance
        if serializer.is_valid():
            serializer.save()
            return Response({'categoryData': serializer.data}, status=status.HTTP_200_OK)

        # Return validation errors if any
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteGroomingCategoryAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        id = request.query_params.get('id')
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            mainUserId = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)
        # mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
        try:
            category = Categories.objects.get(pk=id, user=user)
        except Categories.DoesNotExist:
            return Response({'error': 'Category Not found.'}, status=status.HTTP_404_NOT_FOUND)

        category.delete()
        return Response({'message': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class FetchAllGroomingCategories(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            mainUserId = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)
        # mainUserId = request.query_params.get('userId')
        page_size = int(request.data.get('page_size', 10))
        page = int(request.data.get('page', 1))

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        # Applying filters
        filters = Q()
        if mainUserId:
            filters &= Q(user_id=mainUserId)

        categories = Categories.objects.filter(user=user).order_by('-createdAt')
        serializer = GroomingCategorySerializer(categories, many=True)
        response_data = serializer.data
        if page_size == -1:
            category_serializer_data = response_data
            return Response({
                'categories': category_serializer_data,
                'total_count': categories.count(),
                'page': 1,
                'pages': 1
            }, status=status.HTTP_200_OK)

        # Paginate boarders
        paginator = Paginator(categories, page_size)
        total_count = paginator.count
        try:
            paginated_boarders = paginator.page(page)
        except PageNotAnInteger:
            paginated_boarders = paginator.page(1)
        except EmptyPage:
            paginated_boarders = paginator.page(paginator.num_pages)

        paginated_category_serializer = GroomingCategorySerializer(paginated_boarders, many=True, context={'user': user})
        paginated_category_data = paginated_category_serializer.data

        return Response({
            'categories': paginated_category_data,
            'total_count': total_count,
            'pages': paginator.num_pages,
            'page': page
        }, status=status.HTTP_200_OK)


class SwitchGroomingCategoryStatusAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        id = request.query_params.get('id')
        categoryStatus = request.data.get('status')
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
            return Response({'error': 'User not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            category = Categories.objects.get(pk=id, user=user)
        except Categories.DoesNotExist:
            return Response({'error': 'Category Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = GroomingCategorySerializer(category, data=request.data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class FetchCategoriesByServiceAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        id = request.data.get('id')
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

        # Fetch categories associated with the service
        categories = Categories.objects.filter(pk=id, user=user)
        if not categories.exists():
            return Response({"error": "No categories found for this service."}, status=status.HTTP_204_NO_CONTENT)

        # Serialize the categories
        serializer = GroomingCategorySerializer(categories, many=True, context={'user': user})
        response_data = serializer.data

        return Response(response_data, status=status.HTTP_200_OK)


# class FilterAllCategoriesAPIView(APIView):
#     def post(self, request):
#         category_id = request.query_params.get('categoryId')
#         service_id = request.data.get('services')
#         mainUserId = request.query_params.get('userId')
#
#         if not mainUserId:
#             return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)
#
#         try:
#             user = MainUser.objects.get(id=mainUserId)
#         except MainUser.DoesNotExist:
#             return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
#         if not category_id:
#             return Response({'error': 'MainUser ID not found'}, status=status.HTTP_400_BAD_REQUEST)
#
#         if not service_id:
#             return Response({'error': 'Service Name not found'}, status=status.HTTP_400_BAD_REQUEST)
#
#         category_name = request.data.get('categoryName')
#         # subcategory_id = request.data.get('id')
#         status_filter = request.data.get('status')
#         page_size = int(request.data.get('page_size', 10))
#         page = int(request.data.get('page', 1))
#         filters = Q(id=category_id)  # Filter by main user ID
#
#         if category_name:
#             filters &= Q(categoryName=category_name)
#         if service_id:
#             filters &= Q(services=service_id)
#         if status_filter:
#             filters &= Q(status=status_filter)
#
#         categories = Categories.objects.filter(user=user).order_by('id')  # Ensure consistent order for pagination
#
#         # Check if page_size is -1 to fetch all users
#         if page_size == -1:
#             serializer = GroomingCategorySerializer(categories, many=True, context={'user': user})
#             return Response({
#                 'userData': serializer.data,
#                 'total_count': categories.count(),
#                 'page': 1,
#                 'pages': 1
#             }, status=status.HTTP_200_OK)
#
#         paginator = Paginator(categories, page_size)
#         total_count = paginator.count
#         try:
#             paginated_users = paginator.page(page)
#         except PageNotAnInteger:
#             paginated_users = paginator.page(1)
#         except EmptyPage:
#             paginated_users = paginator.page(paginator.num_pages)
#         serializer = GroomingCategorySerializer(paginated_users, many=True, context={'user': user})
#         return Response({
#             'data': serializer.data,
#             'total_count': total_count,
#             'page': paginated_users.number,
#             'pages': paginator.num_pages
#         }, status=status.HTTP_200_OK)