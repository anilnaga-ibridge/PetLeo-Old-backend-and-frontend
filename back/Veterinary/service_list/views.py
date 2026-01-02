from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated

from ServiceProvider.models import MainUser
from Veterinary.category.serializers import VetCategorySerializer
from Veterinary.service_list.serializers import VetServiceListSerializer
from Veterinary.models import NewVetServiceList, VetSubCategoryList, VetCategories
from CreateCategoriesForAllServices.models import AllCategories
from Veterinary.sub_category.serializers import AllCategoriesSerializer, VetSubCategoryListSerializer
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed


class AddVetServiceAPIView(APIView):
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
        serializer = VetServiceListSerializer(data=request.data, context={'user': user})

        if serializer.is_valid():
            service_name = serializer.validated_data['serviceName']
            category_id = serializer.validated_data['category'].id
            # subcategory_id = serializer.validated_data['subcategory'].id

            # Check if a service with the same name already exists for the selected category and subcategory
            if NewVetServiceList.objects.filter(serviceName=service_name, category=category_id).exists():
                return Response(
                    {'error': 'A service with this name already exists for the selected category and subcategory.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Retrieve the category and subcategory based on the validated data
            try:
                category = VetCategories.objects.get(id=category_id, user=user)
                # subcategory = VetSubCategoryList.objects.get(id=subcategory_id)
            except (VetCategories.DoesNotExist, VetSubCategoryList.DoesNotExist):
                return Response(
                    {'error': 'Category or Subcategory not found.'},
                    status=status.HTTP_404_NOT_FOUND
                )

            # Save the veterinary service
            veterinary_service = serializer.save()

            # Serialize the entire category and subcategory data
            category_serializer = VetCategorySerializer(category, context={'user': user})
            # subcategory_serializer = VetSubCategoryListSerializer(subcategory)

            # Include the serialized category and subcategory data in the response
            response_data = serializer.data
            response_data['categoryData'] = category_serializer.data
            # response_data['subcategoryData'] = subcategory_serializer.data

            return Response(response_data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateVetServiceAPIView(APIView):
    permission_classes=[AllowAny]
    def post(self, request):
        # Extract IDs from query parameters
        facility_id = request.query_params.get('id')
        category_id = request.data.get('categoryId')
        # subcategory_id = request.data.get('subcategoryId')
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
        # Validate presence of required IDs
        if not facility_id:
            return Response({'error': 'Facility ID is required.'}, status=status.HTTP_400_BAD_REQUEST)
        if not category_id:
            return Response({'error': 'Category ID is required.'}, status=status.HTTP_400_BAD_REQUEST)
        # if not subcategory_id:
        #     return Response({'error': 'Sub-category ID is required.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Retrieve the facility instance
            facility = NewVetServiceList.objects.get(pk=facility_id, user=user)
        except NewVetServiceList.DoesNotExist:
            return Response({'error': 'Facility not found.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            # Retrieve the category and subcategory instances
            category = VetCategories.objects.get(id=category_id, user=user)
            # subcategory = VetSubCategoryList.objects.get(id=subcategory_id)
        except (VetCategories.DoesNotExist, VetSubCategoryList.DoesNotExist):
            return Response({'error': 'Category or Subcategory not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Pass the existing facility instance and the request data to the serializer
        serializer = VetServiceListSerializer(facility, data=request.data, partial=True, context={'user': user})

        if serializer.is_valid():
            # Save the validated data, including the updated category and subcategory
            facility.category = category
            # facility.subcategory = subcategory
            facility = serializer.save()

            # Serialize the updated category and subcategory data
            category_serializer = VetCategorySerializer(category, context={'user': user})
            # subcategory_serializer = VetSubCategoryListSerializer(subcategory)

            # Prepare and return the response
            return Response({
                'facilityData': serializer.data,
                'categoryData': category_serializer.data,
                # 'subcategoryData': subcategory_serializer.data,
            }, status=status.HTTP_200_OK)

        # Return any validation errors
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteVetServiceAPIView(APIView):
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
            facility = NewVetServiceList.objects.get(pk=id, user=user)
        except NewVetServiceList.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        facility.delete()
        return Response({'error': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class FetchAllVetServiceFacilityListAPIView(APIView):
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
        page_size = int(request.data.get('page_size', -1))
        page = int(request.data.get('page', 1))

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
        try:
            facilities = NewVetServiceList.objects.filter(user=user).order_by('-createdAt')
        except NewVetServiceList.DoesNotExist:
            return Response({'error': 'Error finding the service facility.'}, status=status.HTTP_400_BAD_REQUEST)

        filters = Q()
        if mainUserId:
            filters &= Q(user_id=mainUserId)

        serializer = VetServiceListSerializer(facilities, many=True, context={'user': user})
        response_data = serializer.data

        if page_size == -1:
            response_data = serializer.data
            for facility in response_data:
                category_id = facility.get('category')
                # logger.info(f"Fetching category data for ID: {category_id}")
                if category_id:
                    try:
                        category = VetCategories.objects.get(pk=category_id, user=user)
                        category_serializer = VetCategorySerializer(category, context={'user': user})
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
                        subcategory = VetSubCategoryList.objects.get(pk=subcategory_id, user=user)
                        subcategory_serializer = VetSubCategoryListSerializer(subcategory, context={'user': user})

                        facility['subcategoryData'] = subcategory_serializer.data
                        facility['subcategoryName'] = subcategory_serializer.data.get('subcategoryName')
                        facility['subCategoryImage'] = subcategory_serializer.data.get('subCategoryImage')
                        facility['subCategoryImage_size'] = subcategory_serializer.data.get('subCategoryImage_size')
                    except VetSubCategoryList.DoesNotExist:
                        facility['subcategoryData'] = 'Sub-category Not Found'
            return Response({
                'serviceFacilities': response_data,
                'total_count': facilities.count(),
                'page': 1,
                'pages': 1}, status=status.HTTP_200_OK)

        paginator = Paginator(facilities, page_size)
        total_count = paginator.count
        try:
            paginated_facilities = paginator.page(page)
        except PageNotAnInteger:
            paginated_facilities = paginator.page(1)
        except EmptyPage:
            paginated_facilities = paginator.page(paginator.num_pages)

        paginated_facility_serializer = VetServiceListSerializer(paginated_facilities, many=True, context={'user': user})
        paginated_facility_data = paginated_facility_serializer.data
        for facility in paginated_facility_data:
            category_id = facility.get('category')
            # logger.info(f"Fetching category data for ID: {category_id}")
            if category_id:
                try:
                    category = VetCategories.objects.get(pk=category_id, user=user)
                    category_serializer = VetCategorySerializer(category, context={'user': user})
                    # Add specific fields from the category serializer without overwriting the subcategory's id
                    facility['categoryData'] = category_serializer.data
                    facility['categoryName'] = category_serializer.data.get('categoryName')
                    facility['categoryImage'] = category_serializer.data.get('categoryImage')
                    facility['categoryImage_size'] = category_serializer.data.get('categoryImage_size')
                except AllCategories.DoesNotExist:
                    facility['categoryData'] = 'Category not found.'
        for facility in paginated_facility_data:
            subcategory_id = facility.get('subcategory')
            if subcategory_id:
                try:
                    subcategory = VetSubCategoryList.objects.get(pk=subcategory_id, user=user)
                    subcategory_serializer = VetSubCategoryListSerializer(subcategory, context={'user': user})

                    facility['subcategoryData'] = subcategory_serializer.data
                    facility['subcategoryName'] = subcategory_serializer.data.get('subcategoryName')
                    facility['subCategoryImage'] = subcategory_serializer.data.get('subCategoryImage')
                    facility['subCategoryImage_size'] = subcategory_serializer.data.get('subCategoryImage_size')
                except VetSubCategoryList.DoesNotExist:
                    facility['subcategoryData'] = 'Sub-category Not Found'
        return Response({
            'serviceFacilities': paginated_facility_data,
            'total_count': total_count,
            'page': page,
            'pages': paginator.num_pages
        }, status=status.HTTP_200_OK)


class SwitchVetServiceStatusAPIView(APIView):
    permission_classes=[AllowAny]
    def post(self, request):
        id = request.data.get('id')
        facilityStatus = request.data.get('status')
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
            facility = NewVetServiceList.objects.get(pk=id, user=user)
        except NewVetServiceList.DoesNotExist:
            return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = VetServiceListSerializer(facility, data=request.data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateVeterinaryServiceStaffAPIView(APIView):
    permission_classes=[AllowAny]
    def post(self, request, format=None):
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

        veterinary_service = NewVetServiceList.objects.get(pk=pk, user=user)
        serializer = VetServiceListSerializer(veterinary_service, data=request.data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)