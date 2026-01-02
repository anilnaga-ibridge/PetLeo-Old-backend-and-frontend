from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated

from ServiceProvider.models import MainUser
from StaticServices.models import Services
from StaticServices.serializers import ServicesChoicesSerializer
from .serializers import ListUsersSerializer


class FilterAllUsersAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request, *args, **kwargs):
        try:
            # Extract service ID from the request (assuming it's passed as a query parameter)
            service_id = request.data.get('service_id', None)
            if service_id:
                # If service_id is provided, filter users based on the service
                service = Services.objects.get(id=service_id)
                users = MainUser.objects.filter(services=service)
            else:
                # If no service_id is provided, return all users
                users = MainUser.objects.all()

            # Fetch services for each user
            users_data = []
            for user in users:
                # Get all services for the current user
                services = Services.objects.filter(id__in=user.services.values_list('id', flat=True))
                service_serializer = ServicesChoicesSerializer(services, many=True)

                # Serialize user data and add the services
                user_data = ListUsersSerializer(user).data
                user_data['services_details'] = service_serializer.data  # Add services details
                users_data.append(user_data)

            return Response(users_data, status=status.HTTP_200_OK)

        except Services.DoesNotExist:
            return Response({"error": "Service not found."}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# class FilterAllUsersAPIView(APIView):
#     def post(self, request):
#         role = request.data.get('role_id')
#         plan = request.data.get('plan')
#         status_filter = request.data.get('status')
#
#         # Check if page_size and page are provided, otherwise set defaults
#         page_size = request.data.get('page_size', 10)  # Default to 10 if not provided
#         page = request.data.get('page', 1)  # Default to 1 if not provided
#
#         # Ensure that page_size and page are valid integers
#         try:
#             page_size = int(page_size)
#             page = int(page)
#         except ValueError:
#             return Response({'error': 'Invalid page_size or page value.'}, status=status.HTTP_400_BAD_REQUEST)
#
#         filters = Q()
#
#         if role:
#             filters &= Q(role=role)
#         if plan:
#             filters &= Q(plan=plan)
#         if status_filter:
#             filters &= Q(status=status_filter)
#
#         try:
#             users = MainUser.objects.filter(filters)
#
#             # Check if page_size is -1 to fetch all users
#             if page_size == -1:
#                 serializer = ListUsersSerializer(users, many=True)
#                 return Response({
#                     'userData': serializer.data,
#                     'total_count': users.count(),
#                     'page': 1,
#                     'pages': 1
#                 }, status=status.HTTP_200_OK)
#
#             paginator = Paginator(users, page_size)
#             total_count = paginator.count
#
#             try:
#                 paginated_users = paginator.page(page)
#             except PageNotAnInteger:
#                 paginated_users = paginator.page(1)
#             except EmptyPage:
#                 paginated_users = paginator.page(paginator.num_pages)
#
#             serializer = ListUsersSerializer(paginated_users, many=True)
#             # allUsersSerializers = RegisterSerializer(users, many=True)
#             return Response({
#
#                 'userData': serializer.data,
#                 # 'allUsersWithRoleData': allUsersSerializers.data,
#                 'total_count': total_count,
#                 'page': paginated_users.number,
#                 'pages': paginator.num_pages
#             }, status=status.HTTP_200_OK)
#
#         except MainUser.DoesNotExist:
#             return Response({'error': 'No users found.'}, status=status.HTTP_404_NOT_FOUND)
#----------------------------------------------------------------------------------------------------------------------
# class FilterAllUsersAPIView(APIView):
#     def post(self, request):
#         role = request.data.get('role_id')
#         plan = request.data.get('plan')
#         status_filter = request.data.get('status')
#         page_size = int(request.data.get('page_size'))
#         page = int(request.data.get('page'))
#
#         filters = Q()
#
#         if role:
#             filters &= Q(role=role)
#         if plan:
#             filters &= Q(plan=plan)
#         if status_filter:
#             filters &= Q(status=status_filter)
#
#         try:
#             users = MainUser.objects.all()
#             # allUsers = MainUser.objects.all()
#
#             # Check if page_size is -1 to fetch all users
#             if page_size == -1:
#                 serializer = ListUsersSerializer(users, many=True)
#                 return Response({
#                     'userData': serializer.data,
#                     'total_count': users.count(),
#                     'page': 1,
#                     'pages': 1
#                 }, status=status.HTTP_200_OK)
#
#             paginator = Paginator(users, page_size)
#             total_count = paginator.count
#
#             try:
#                 paginated_users = paginator.page(page)
#             except PageNotAnInteger:
#                 paginated_users = paginator.page(1)
#             except EmptyPage:
#                 paginated_users = paginator.page(paginator.num_pages)
#
#             serializer = ListUsersSerializer(paginated_users, many=True)
#             allUsersSerializers = RegisterSerializer(users, many=True)
#             return Response({
#                 'userData': serializer.data,
#                 'allUsersWithRoleData': allUsersSerializers.data,
#                 'total_count': total_count,
#                 'page': paginated_users.number,
#                 'pages': paginator.num_pages
#             }, status=status.HTTP_200_OK)
#
#         except MainUser.DoesNotExist:
#             return Response({'error': 'No users found.'}, status=status.HTTP_404_NOT_FOUND)



