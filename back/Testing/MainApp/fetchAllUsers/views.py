from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from ServiceProvider.models import MainUser
from ServiceProvider.fetchAllUsers.serializers import ListUsersSerializer


class FilterAllUsersAPIView(APIView):
    def post(self, request):
        role = request.data.get('role')
        plan = request.data.get('plan')
        status_filter = request.data.get('status')
        page_size = int(request.data.get('page_size'))
        page = int(request.data.get('page'))

        filters = Q()

        if role:
            filters &= Q(role=role)
        if plan:
            filters &= Q(plan=plan)
        if status_filter:
            filters &= Q(status=status_filter)

        try:

            users = MainUser.objects.filter(filters)

            # Check if page_size is -1 to fetch all users
            if page_size == -1:
                serializer = ListUsersSerializer(users, many=True)
                return Response({
                    'userData': serializer.data,
                    'total_count': users.count(),
                    'page': 1,
                    'pages': 1
                }, status=status.HTTP_200_OK)

            paginator = Paginator(users, page_size)
            total_count = paginator.count

            try:
                paginated_users = paginator.page(page)
            except PageNotAnInteger:
                paginated_users = paginator.page(1)
            except EmptyPage:
                paginated_users = paginator.page(paginator.num_pages)

            serializer = ListUsersSerializer(paginated_users, many=True)
            return Response({
                'userData': serializer.data,
                'total_count': total_count,
                'page': paginated_users.number,
                'pages': paginator.num_pages
            }, status=status.HTTP_200_OK)

        except MainUser.DoesNotExist:
            return Response({'error': 'No users found.'}, status=status.HTTP_404_NOT_FOUND)
