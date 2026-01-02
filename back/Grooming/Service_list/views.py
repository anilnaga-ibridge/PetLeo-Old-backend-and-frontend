from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView
from rest_framework import status, viewsets
from rest_framework.response import Response

from ServiceProvider.models import MainUser
from .serializers import GroomingServiceListSerializer, GroomingSubCategoryListSerializer
from Grooming.models import GroomingServiceList, GroomingSubCategoryList, Categories
from Grooming.category.serializers import GroomingCategorySerializer
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed


class AddGroomingServiceAPIView(APIView):
    permission_classes=[AllowAny]
    def post(self, request):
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

        serializer = GroomingServiceListSerializer(data=request.data, context={'user': user})

        if serializer.is_valid():
            service_name = serializer.validated_data['serviceName']
            category_id = serializer.validated_data['groomingCategory'].id
            # subcategory_id = serializer.validated_data['subcategory'].id

            # Check if a service with the same name already exists for the selected category and subcategory
            if GroomingServiceList.objects.filter(
                    serviceName=service_name,
                    groomingCategory=category_id,
                    user=user,
                    # subcategory=subcategory_id
            ).exists():
                return Response(
                    {'error': 'A service with this name already exists for the selected category and subcategory.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Retrieve the category and subcategory based on the validated data
            try:
                category = Categories.objects.get(id=category_id, user=user)
            except (Categories.DoesNotExist, GroomingSubCategoryList.DoesNotExist):
                return Response(
                    {'error': 'Category or Subcategory not found.'},
                    status=status.HTTP_404_NOT_FOUND
                )

            subcategories = GroomingSubCategoryList.objects.filter(groomingCategory=category, user=user)
            subcategory_serializer = GroomingSubCategoryListSerializer(subcategories, many=True, context={'user': user})

            # Save the grooming service
            grooming_service = serializer.save()

            # Serialize the entire category and subcategory data
            category_serializer = GroomingCategorySerializer(category, context={'user': user})

            # Include the serialized category and subcategory data in the response
            response_data = serializer.data
            response_data['categoryData'] = category_serializer.data
            response_data['subcategoryData'] = subcategory_serializer.data

            return Response(response_data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateGroomingServiceAPIView(APIView):
    permission_classes=[AllowAny]
    def post(self, request):
        id = request.query_params.get('id')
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

        # Fetch the grooming service facility using the provided ID
        try:
            facility = GroomingServiceList.objects.get(pk=id, user=user)
        except GroomingServiceList.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Initialize the serializer with the existing facility data and request data for updates
        serializer = GroomingServiceListSerializer(facility, data=request.data, partial=True)

        if serializer.is_valid():
            # Fetch the category from validated data, if provided
            category = serializer.validated_data.get('groomingCategory', facility.groomingCategory)

            # Fetch the category object to ensure it exists
            try:
                category_instance = Categories.objects.get(id=category.id, user=user)
            except Categories.DoesNotExist:
                return Response({'error': 'Category not found.'}, status=status.HTTP_404_NOT_FOUND)

            # Fetch related subcategories based on the selected category
            subcategories = GroomingSubCategoryList.objects.filter(groomingCategory=category_instance, user=user)
            subcategory_serializer = GroomingSubCategoryListSerializer(subcategories, many=True, context={'user': user})

            # Serialize the category data
            category_serializer = GroomingCategorySerializer(category_instance, context={'user': user})
            # Update and save the facility with the validated data
            serializer.save(groomingCategory=category_instance)
            # Include the serialized category and subcategory data in the response
            response_data = serializer.data
            response_data['categoryData'] = category_serializer.data
            response_data['subcategoryData'] = subcategory_serializer.data

            return Response(response_data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteGroomingServiceAPIView(APIView):
    permission_classes=[AllowAny]
    def post(self, request):
        id = request.query_params.get('id')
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
        try:
            facility = GroomingServiceList.objects.get(pk=id, user=user)
        except GroomingServiceList.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        facility.delete()
        return Response({'error': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class FetchAllGroomingServicesAPIView(APIView):
    permission_classes=[AllowAny]
    def post(self, request):
        response_data = []
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            mainUserId = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)
        # mainUserId = request.query_params.get('userId')
        page_size = int(request.data.get('page_size', -1))
        page = int(request.data.get('page', 1))

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        facilities = GroomingServiceList.objects.filter(user=user).order_by('-createdAt')

        def attach_facility_data(facility_data_list):
            for facility_data in facility_data_list:
                facility_id = facility_data.get('id')

                try:
                    # Retrieve category associated with the grooming service
                    category = Categories.objects.get(pk=facility_data.get('groomingCategory'))
                    category_data = GroomingCategorySerializer(category, context={'user': user}).data

                    # Fetch subcategories related to the category
                    subcategories = GroomingSubCategoryList.objects.filter(groomingCategory=category, user=user)
                    subcategory_data = GroomingSubCategoryListSerializer(
                        subcategories, many=True, context={'user': user}
                    ).data

                    # Add category and subcategory data to facility
                    category_data['subcategories'] = subcategory_data
                    facility_data['categoryData'] = category_data
                except Categories.DoesNotExist:
                    facility_data['categoryData'] = None

        # Handle non-paginated response
        if page_size == -1:
            facility_serializer = GroomingServiceListSerializer(facilities, many=True, context={'user': user})
            facility_data = facility_serializer.data
            attach_facility_data(facility_data)
            return Response({
                'facilities': facility_data,
                'total_count': facilities.count(),
                'page': 1,
                'pages': 1,
            }, status=status.HTTP_200_OK)

        # Paginate response
        paginator = Paginator(facilities, page_size)
        try:
            paginated_facilities = paginator.page(page)
        except PageNotAnInteger:
            paginated_facilities = paginator.page(1)
        except EmptyPage:
            paginated_facilities = paginator.page(paginator.num_pages)

        paginated_facility_serializer = GroomingServiceListSerializer(
            paginated_facilities, many=True, context={'user': user}
        )
        paginated_facility_data = paginated_facility_serializer.data
        attach_facility_data(paginated_facility_data)

        return Response({
            'facilities': paginated_facility_data,
            'total_count': paginator.count,
            'page': page,
            'pages': paginator.num_pages,
        }, status=status.HTTP_200_OK)


class FetchGroomingServiceByIdAPIView(APIView):
    permission_classes=[AllowAny]  # Adjust permissions as needed

    def post(self, request):
        # Expect 'id' to be provided in the request query parameters for POST requests
        facility_id = request.query_params.get('id')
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

        if not facility_id:
            return Response({'error': 'ID not provided.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Fetch the grooming service by its primary key
            facility = GroomingServiceList.objects.get(pk=facility_id, user=user)
        except GroomingServiceList.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Serialize the grooming service
        facility_data = GroomingServiceListSerializer(facility, context={'user': user}).data

        # Fetch the related category and subcategories if they exist
        try:
            category = facility.groomingCategory
            category_data = GroomingCategorySerializer(category, context={'user': user}).data

            # Fetch subcategories related to the category
            subcategories = GroomingSubCategoryList.objects.filter(groomingCategory=category, user=user)
            subcategory_data = GroomingSubCategoryListSerializer(subcategories, many=True, context={'user': user}).data

            # Include subcategory data within category data
            category_data['subcategories'] = subcategory_data
            facility_data['categoryData'] = category_data
        except Categories.DoesNotExist:
            # Handle if the category is not found
            facility_data['categoryData'] = None

        return Response(facility_data, status=status.HTTP_200_OK)


class SwitchGroomingServiceStatusAPIView(APIView):
    permission_classes=[AllowAny]
    def post(self, request):
        # Extracting the 'id' and 'status' from the request data
        facility_id = request.data.get('id')
        facility_status = request.data.get('status')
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

        if not facility_id:
            return Response({'error': 'ID not provided.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Fetch the grooming service by its primary key
            facility = GroomingServiceList.objects.get(pk=facility_id ,user=user)
        except GroomingServiceList.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Updating the status of the facility
        if facility_status is not None:
            facility.status = facility_status
            facility.save(update_fields=['status'])

            # Serialize the updated facility to return the latest state
            serializer = GroomingServiceListSerializer(facility, context={'user': user})
            return Response(serializer.data, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Status not provided.'}, status=status.HTTP_400_BAD_REQUEST)


class UpdateGroomingServiceStaffAPIView(APIView):
    permission_classes=[AllowAny]
    def post(self, request, format=None):
        # Get the primary key from query parameters
        pk = request.query_params.get('pk')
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

        if not pk:
            return Response({"error": "pk is required in query parameters."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Retrieve the GroomingServiceList object by pk
            grooming_service = GroomingServiceList.objects.get(pk=pk, user=user)
        except GroomingServiceList.DoesNotExist:
            return Response({"error": "Grooming service not found."}, status=status.HTTP_404_NOT_FOUND)

        # Initialize the serializer with the partial update data
        serializer = GroomingServiceListSerializer(grooming_service, data=request.data, partial=True, context={'user': user})

        # Validate and save the data if it's valid
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        # Return errors if the serializer is invalid
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)