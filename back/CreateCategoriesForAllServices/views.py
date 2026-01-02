from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response

from ServiceProvider.models import MainUser
from .serializers import AllCategoriesSerializer
from CreateCategoriesForAllServices.models import Services, AllCategories
from django.http import QueryDict
from StaticServices.serializers import ServicesChoicesSerializer


class AddCategoryAPIView(APIView):
    def post(self, request):
        # Retrieve categoryChoiceId and categoryChoices from the request
        services_choice_id = request.data.get('services')
        services_choices_str = request.data.get('services', [])
        services_choices_pks = []

        mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        # Convert categoryChoices from strings to PKs
        for choice in services_choices_str:
            try:
                services_choice_instance = Services.objects.get(display=choice)
                services_choices_str.append(services_choice_instance.pk)
            except Services.DoesNotExist:
                print(f'CategoryChoice not found: {choice}')
                continue

        # Retrieve the categoryChoiceData instance
        service_choice_data = None
        if services_choice_id:
            try:
                service_choice_data = Services.objects.get(pk=services_choice_id)
            except Services.DoesNotExist:
                print(f'CategoryChoice not found: {services_choice_id}')

        # Update the request data with the PKs for categoryChoices
        mutable_data = QueryDict(mutable=True)
        mutable_data.update(request.data)
        mutable_data.setlist('Services', services_choices_pks)

        # Associate the user with the category being created
        data = request.data.copy()
        data['user'] = user.id  # Assuming the AllCategories model has a `user` field (ForeignKey to MainUser)

        serializer = AllCategoriesSerializer(data=mutable_data, context={'user': user})

        if serializer.is_valid():
            serializer.save()

            # If service_choice_data exists, serialize it
            service_choice_data_response = None
            if service_choice_data:
                service_choice_data_response = ServicesChoicesSerializer(service_choice_data).data

            return Response({
                'categoryData': serializer.data,
                'Service': service_choice_data_response  # Optional: include categoryChoiceData if available
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateCategoryAPIView(APIView):
    def post(self, request):
        # Fetch the ID from the query parameters
        id = request.query_params.get('id')
        category_name = request.data.get('categoryName')
        mainService_id = request.data.get('services')
        mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
        if not id:
            return Response({'detail': 'ID parameter is required.'}, status=status.HTTP_400_BAD_REQUEST)

        if AllCategories.objects.filter(categoryName=category_name, services=mainService_id, user=user).exclude(pk=id).exists():
                return Response({"error": f"A category with the name '{category_name}' already exists."},
                                status=status.HTTP_400_BAD_REQUEST)

        try:
            # Attempt to retrieve the category with the provided ID
            category = AllCategories.objects.get(pk=id, user=user)
        except AllCategories.DoesNotExist:
            # Return a 404 error if the category is not found
            return Response({'error': 'Category not found.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            mainService = Services.objects.get(pk=mainService_id)
        except Services.DoesNotExist:
            return Response({'error': 'Service Not found.'})

        # Initialize the serializer with the existing category instance
        serializer = AllCategoriesSerializer(category, data=request.data, partial=True, context={'user': user})

        # Check if the serializer is valid and save the updated instance
        if serializer.is_valid():
            serializer.save()
            return Response({'categoryData': serializer.data}, status=status.HTTP_200_OK)

        # Return validation errors if any
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteCategoryAPIView(APIView):
    def post(self, request):
        id = request.query_params.get('id')
        mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
        try:
            category = AllCategories.objects.get(pk=id, user=user)
        except AllCategories.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        category.delete()
        return Response({'detail': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class FetchAllCategoriesWithServicesAPIView(APIView):
    def post(self, request):
        mainUserId = request.query_params.get('userId')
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

        categories = AllCategories.objects.filter(user=user).order_by('serial_number')
        serializer = AllCategoriesSerializer(categories, many=True)
        response_data = serializer.data
        if page_size == -1:
            category_serializer_data = serializer.data
            for category in response_data:
                service_id = category.get('services')

                if service_id:
                    try:
                        service = Services.objects.get(pk=service_id)
                        service_serializer = ServicesChoicesSerializer(service)
                        category['servicesData'] = service_serializer.data
                    except Services.DoesNotExist:
                        category['servicesData'] = 'Service Not Found.'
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

        paginated_category_serializer = AllCategoriesSerializer(paginated_boarders, many=True, context={'user': user})
        paginated_category_data = paginated_category_serializer.data

        for category in paginated_category_data:
            service_id = category.get('services')

            if service_id:
                try:
                    service = Services.objects.get(pk=service_id)
                    service_serializer = ServicesChoicesSerializer(service)
                    category['servicesData'] = service_serializer.data
                except Services.DoesNotExist:
                    category['servicesData'] = 'Service Not Found.'

        return Response({
            'categories': paginated_category_data,
            'total_count': total_count,
            'pages': paginator.num_pages,
            'page': page
        }, status=status.HTTP_200_OK)


class SwitchCategoryStatusAPIView(APIView):
    def post(self, request):
        id = request.data.get('id')
        categoryStatus = request.data.get('status')
        mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            category = AllCategories.objects.get(pk=id, user=user)
        except AllCategories.DoesNotExist:
            return Response({'error': 'Category Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = AllCategoriesSerializer(category, data=request.data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class FetchCategoriesByServiceAPIView(APIView):
    def post(self, request):
        service_name = request.data.get('serviceName')
        mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        if not service_name:
            return Response({"error": "Service name is required."}, status=status.HTTP_400_BAD_REQUEST)

        # Find the service by name
        try:
            service = Services.objects.get(name=service_name)
        except Services.DoesNotExist:
            return Response({"error": "Service not found."}, status=status.HTTP_204_NO_CONTENT)

        # Fetch categories associated with the service
        categories = AllCategories.objects.filter(services=service, user=user)
        if not categories.exists():
            return Response({"error": "No categories found for this service."}, status=status.HTTP_204_NO_CONTENT)

        # Serialize the categories
        serializer = AllCategoriesSerializer(categories, many=True, context={'user': user})
        response_data = serializer.data

        for category in response_data:
            service_id = category.get('services')

            if service_id:
                try:
                    service = Services.objects.get(pk=service_id)
                    service_serializer = ServicesChoicesSerializer(service)
                    category['servicesData'] = service_serializer.data
                except Services.DoesNotExist:
                    category['servicesData'] = 'Service Not Found.'

        return Response(response_data, status=status.HTTP_200_OK)


class FilterAllCategoriesAPIView(APIView):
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
            return Response({'error': 'MainUser ID not found'}, status=status.HTTP_400_BAD_REQUEST)

        if not service_id:
            return Response({'error': 'Service Name not found'}, status=status.HTTP_400_BAD_REQUEST)

        category_name = request.data.get('categoryName')
        # subcategory_id = request.data.get('id')
        status_filter = request.data.get('status')
        page_size = int(request.data.get('page_size', 10))
        page = int(request.data.get('page', 1))
        filters = Q(id=category_id)  # Filter by main user ID

        if category_name:
            filters &= Q(categoryName=category_name)
        if service_id:
            filters &= Q(services=service_id)
        if status_filter:
            filters &= Q(status=status_filter)

        categories = AllCategories.objects.filter(user=user).order_by('id')  # Ensure consistent order for pagination

        # Check if page_size is -1 to fetch all users
        if page_size == -1:
            serializer = AllCategoriesSerializer(categories, many=True, context={'user': user})
            return Response({
                'userData': serializer.data,
                'total_count': categories.count(),
                'page': 1,
                'pages': 1
            }, status=status.HTTP_200_OK)

        paginator = Paginator(categories, page_size)
        total_count = paginator.count
        try:
            paginated_users = paginator.page(page)
        except PageNotAnInteger:
            paginated_users = paginator.page(1)
        except EmptyPage:
            paginated_users = paginator.page(paginator.num_pages)
        serializer = AllCategoriesSerializer(paginated_users, many=True, context={'user': user})
        return Response({
            'data': serializer.data,
            'total_count': total_count,
            'page': paginated_users.number,
            'pages': paginator.num_pages
        }, status=status.HTTP_200_OK)