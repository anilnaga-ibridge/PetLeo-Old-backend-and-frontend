from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q
from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response

from ServiceProvider.models import MainUser
from .serializers import AllCategoriesSerializer
from CreateCategoriesForAllServices.models import Services
from SuperAdmin.models import GlobalServiceCategory
from StaticServices.serializers import ServicesChoicesSerializer


class CreateCategoryAPI(APIView):
    def post(self, request):
        serviceId = request.data.get('services')
        categoryName = request.data.get('name')
        
        try:
            service = Services.objects.get(pk=serviceId)
        except Services.DoesNotExist:
            return Response({'error': 'Error fiding the service'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            category = GlobalServiceCategory.objects.filter(Q(name__iexact=categoryName), services_id=serviceId).exists()
        except GlobalServiceCategory.DoesNotExist:
            return Response({'error': f'Category for the {service.display} already exists.'}, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = AllCategoriesSerializer(data=request.data)
        if serializer.is_valid():
                serializer.save()

                # # Serialize service choice data if available
                # service_choice_data_response = (
                #     ServicesChoicesSerializer(service_choice_data).data if service_choice_data else None
                # )

                return Response({
                    'categoryData': serializer.data,
                    # 'service': service_choice_data_response  # Optional: include service data if available
                }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AddCategoryAPIView(APIView):
    def post(self, request):
        
        # Retrieve services from the request
        services_choice_id = request.data.get('services')
        services_choices_str = request.data.getlist('services')  # Get as list
        services_choices_pks = []

        # Convert service display values to primary keys
        for choice in services_choices_str:
            try:
                service_instance = Services.objects.get(display=choice)
                services_choices_pks.append(service_instance.pk)  # Append PKs correctly
            except Services.DoesNotExist:
                print(f'Service not found: {choice}')
                continue

        # Retrieve the service instance based on ID (if provided)
        service_choice_data = None
        if services_choice_id:
            try:
                service_choice_data = Services.objects.get(pk=services_choice_id)
            except Services.DoesNotExist:
                print(f'Service not found: {services_choice_id}')

        # Make a mutable copy of request data and update the services field
        mutable_data = request.data.copy()
        mutable_data.setlist('services', services_choices_pks)

        # Serialize and validate data
        serializer = AllCategoriesSerializer(data=mutable_data)
        if serializer.is_valid():
            serializer.save()

            # Serialize service choice data if available
            service_choice_data_response = (
                ServicesChoicesSerializer(service_choice_data).data if service_choice_data else None
            )

            return Response({
                'categoryData': serializer.data,
                'service': service_choice_data_response  # Optional: include service data if available
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateCategoryAPIView(APIView):
    def post(self, request):
        # Fetch the ID from the query parameters
        id = request.query_params.get('id')
        category_name = request.data.get('name')
        mainService_id = request.data.get('services')
        # mainUserId = request.query_params.get('userId')
        if not id:
            return Response({'detail': 'ID parameter is required.'}, status=status.HTTP_400_BAD_REQUEST)

        if GlobalServiceCategory.objects.filter(Q(name__iexact=category_name), services=mainService_id).exclude(pk=id).exists():
                return Response({"error": f"A category with the name '{category_name}' already exists."},
                                status=status.HTTP_400_BAD_REQUEST)

        try:
            # Attempt to retrieve the category with the provided ID
            category = GlobalServiceCategory.objects.get(pk=id)
        except GlobalServiceCategory.DoesNotExist:
            # Return a 404 error if the category is not found
            return Response({'error': 'Category not found.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            mainService = Services.objects.get(pk=mainService_id)
        except Services.DoesNotExist:
            return Response({'error': 'Service Not found.'})

        # Initialize the serializer with the existing category instance
        serializer = AllCategoriesSerializer(category, data=request.data, partial=True)

        # Check if the serializer is valid and save the updated instance
        if serializer.is_valid():
            serializer.save()
            return Response({'categoryData': serializer.data}, status=status.HTTP_200_OK)

        # Return validation errors if any
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteCategoryAPIView(APIView):
    def post(self, request):
        id = request.query_params.get('id')
        # mainUserId = request.query_params.get('userId')

        # if not mainUserId:
        #     return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        # try:
        #     user = MainUser.objects.get(id=mainUserId)
        # except MainUser.DoesNotExist:
        #     return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
        try:
            category = GlobalServiceCategory.objects.get(pk=id)
        except GlobalServiceCategory.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        category.delete()
        return Response({'detail': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


class FetchAllCategoriesWithServicesAPIView(APIView):
    def post(self, request):
        # mainUserId = request.query_params.get('userId')
        page_size = int(request.data.get('page_size', 10))
        page = int(request.data.get('page', 1))

        # if not mainUserId:
        #     return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        # try:
        #     user = MainUser.objects.get(id=mainUserId)
        # except MainUser.DoesNotExist:
        #     return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        # Applying filters
        filters = Q()
        # if mainUserId:
        #     filters &= Q(user_id=mainUserId)

        categories = GlobalServiceCategory.objects.filter(filters).order_by('-createdAt').first()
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

        paginated_category_serializer = AllCategoriesSerializer(paginated_boarders, many=True)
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
        # mainUserId = request.query_params.get('userId')

        # if not mainUserId:
        #     return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        # try:
        #     user = SuperAdmin.objects.get(id=mainUserId)
        # except MainUser.DoesNotExist:
        #     return Response({'error': 'User not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            category = GlobalServiceCategory.objects.get(pk=id)
        except GlobalServiceCategory.DoesNotExist:
            return Response({'error': 'Category Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = AllCategoriesSerializer(category, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class FetchCategoriesByServiceAPIView(APIView):
    def post(self, request):
        service_name = request.data.get('serviceName')
        # mainUserId = request.query_params.get('userId')

        # if not mainUserId:
        #     return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        # try:
        #     user = MainUser.objects.get(id=mainUserId)
        # except MainUser.DoesNotExist:
        #     return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        if not service_name:
            return Response({"error": "Service name is required."}, status=status.HTTP_400_BAD_REQUEST)

        # Find the service by name
        try:
            service = Services.objects.get(name=service_name)
        except Services.DoesNotExist:
            return Response({"error": "Service not found."}, status=status.HTTP_204_NO_CONTENT)

        # Fetch categories associated with the service
        categories = GlobalServiceCategory.objects.filter(services=service)
        if not categories.exists():
            return Response({"error": "No categories found for this service."}, status=status.HTTP_204_NO_CONTENT)

        # Serialize the categories
        serializer = AllCategoriesSerializer(categories, many=True)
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

        categories = GlobalServiceCategory.objects.filter(user=user).order_by('id')  # Ensure consistent order for pagination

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