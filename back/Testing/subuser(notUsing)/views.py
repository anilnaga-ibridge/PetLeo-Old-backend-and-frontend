import random
import uuid

from django.core.paginator import PageNotAnInteger, Paginator, EmptyPage
from django.db.models import Q

from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from psycopg2 import IntegrityError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken

from conf import settings
from .serializers import SubuserSerializer, ListSubUsersSerializer
from ServiceProvider.models import Subuser, MainUser
from utils import send_password_creation_email


class AddNewSubuser(APIView):
    def generate_user_token(self, subuser):
        refresh = RefreshToken.for_user(subuser)
        access_token = str(refresh.access_token)
        bearer_token = f"Bearer {access_token}"
        # subuser.token = bearer_token
        subuser.save()
        return access_token

    def post(self, request, format=None):
        main_user_id = request.query_params.get('id')
        email = request.data.get('email')
        contact = request.data.get('contact')

        if not main_user_id:
            return Response({'error': "Main User's ID is required"}, status=status.HTTP_400_BAD_REQUEST)

        if not email or not contact:
            return Response({'error': 'Email and phone number are required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            service_provider = MainUser.objects.get(id=uuid.UUID(main_user_id))
        except (MainUser.DoesNotExist, ValueError):
            return Response({'error': 'MainUser not found or invalid ID.'}, status=status.HTTP_404_NOT_FOUND)

        if Subuser.objects.filter(email=email).exists() or MainUser.objects.filter(email=email).exists():
            return Response({'error': 'Email already exists in the database.'}, status=status.HTTP_400_BAD_REQUEST)

        if Subuser.objects.filter(contact=contact).exists() or MainUser.objects.filter(contact=contact).exists():
            return Response({'error': 'Phone number already exists in the database.'},
                            status=status.HTTP_400_BAD_REQUEST)

        request.data['mainUser'] = main_user_id

        serializer = SubuserSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save(mainUser=service_provider)
            # token = self.generate_user_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            password_reset_url = f"http://localhost:5173/serviceprovider/subuser/reset-password-v2/?id={uid}"

            # Uncomment to send the email
            # send_password_creation_email(user, password_reset_url)

            return Response(SubuserSerializer(user).data, status=status.HTTP_201_CREATED)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class FetchSubuserByID(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request, format=None):
        subuser_id = request.query_params.get('id')
        if not subuser_id:
            return Response({'message': "User's ID is required in query parameters."},
                            status=status.HTTP_400_BAD_REQUEST)

        try:
            subuser = Subuser.objects.get(id=subuser_id)
            serializer = SubuserSerializer(subuser)
            return Response({'message': 'User Fetched successfully',
                             'subuser_data': serializer.data
                             }, status=status.HTTP_200_OK)
        except MainUser.DoesNotExist:
            return Response({'message': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)


class FetchSubusersByMainUserID(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request, format=None):
        main_user_id = request.query_params.get('id')
        if not main_user_id:
            return Response({'message': "Main user's ID is required in query parameters."},
                            status=status.HTTP_400_BAD_REQUEST)

        subusers = Subuser.objects.filter(mainUser_id=main_user_id)
        serializer = SubuserSerializer(subusers, many=True)

        if not subusers.exists():
            return Response({'message': 'No Subusers found.',
                             'subusers_data': serializer.data
                             }, status=status.HTTP_200_OK)

        if serializer.data:
            return Response({'message': 'Subusers fetched successfully',
                         'subusers_data': serializer.data
                         }, status=status.HTTP_200_OK)
        else:
            return Response({'message': "No data"})


class UpdateSubuser(APIView):
    def post(self, request, format=None):
        subuser_id = request.data.get('subuserId')
        service_provider_id = request.data.get('mainId')

        if not subuser_id:
            return Response({'message': "SubUser's ID is required."}, status=status.HTTP_400_BAD_REQUEST)

        if not service_provider_id:
            return Response({'message': "MainUser's ID is required."}, status=status.HTTP_400_BAD_REQUEST)

        email = request.data.get('email')
        contact = request.data.get('contact')

        if Subuser.objects.filter(email=email).exclude(id=subuser_id).exists():
            return Response({'error': 'Email already exists in Sub-Users.'}, status=status.HTTP_400_BAD_REQUEST)

        if MainUser.objects.filter(email=email).exists():
            return Response({'error': 'Email already exists in Main-Users.'}, status=status.HTTP_400_BAD_REQUEST)

        if Subuser.objects.filter(contact=contact).exclude(id=subuser_id).exists():
            return Response({'error': 'Phone number already exists in Sub-Users.'}, status=status.HTTP_400_BAD_REQUEST)

        if MainUser.objects.filter(contact=contact).exists():
            return Response({'error': 'Phone number already exists in Main-Users.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            service_provider = MainUser.objects.get(id=uuid.UUID(service_provider_id))
        except MainUser.DoesNotExist:
            return Response({'error': "MainUser's ID not found."}, status=status.HTTP_404_NOT_FOUND)

        try:
            subuser = Subuser.objects.get(id=uuid.UUID(subuser_id), mainUser_id=service_provider)
        except Subuser.DoesNotExist:
            return Response({'error': "Subuser's ID not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = SubuserSerializer(subuser, data=request.data, partial=True)
        if serializer.is_valid():
            updated_subuser = serializer.save()
            return Response(SubuserSerializer(updated_subuser).data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteSubuser(APIView):
    def post(self, request):
        subuserId = request.data.get('subuserId')
        serviceProviderId = request.data.get('id')
        if not subuserId:
            return Response({'error': "Subuser's ID is required in parameters."}, status=status.HTTP_400_BAD_REQUEST)

        if not serviceProviderId:
            return Response({'error': "MainUser's ID is required in parameters."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            service_provider = MainUser.objects.get(id=serviceProviderId)
        except MainUser.DoesNotExist:
            return Response({'error': 'Main User not found.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            subuser = Subuser.objects.get(id=subuserId, mainUser=service_provider)
            subuser.delete()
            return Response({'message': 'Subuser deleted successfully.'}, status=status.HTTP_200_OK)
        except Subuser.DoesNotExist:
            return Response({'error': 'Subuser not found or does not belong to the specified MainUser.'}, status=status.HTTP_404_NOT_FOUND)


class GetAllSubuser(APIView):
    def post(self, request):
        service_provider_id = request.query_params.get('id')
        if not service_provider_id:
            return Response({'error': 'Main User / MainUser ID is required'})

        sub_role = request.data.get('user_role')
        sub_plan = request.data.get('plan')
        status_filter = request.data.get('status')

        filters = Q(MainUser_id=service_provider_id)
        if sub_role:
            filters &= Q(role=sub_role)
        if sub_plan:
            filters &= Q(plan=sub_plan)
        if status_filter:
            filters &= Q(status=status_filter)

        try:
            subuser = Subuser.objects.filter(filters)

        except Subuser.DoesNotExist:
            return Response({'error': 'No subusers found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = SubuserSerializer(subuser, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class FilterAllSubUsersAPIView(APIView):
    def post(self, request):
        main_id = request.query_params.get('id')
        if not main_id:
            return Response({'error': 'MainUser ID not found'}, status=status.HTTP_400_BAD_REQUEST)

        role = request.data.get('user_role')
        plan = request.data.get('plan')
        status_filter = request.data.get('status')
        page_size = int(request.data.get('page_size', 10))
        page = int(request.data.get('page', 1))

        filters = Q(mainUser_id=main_id)  # Filter by main user ID

        if role:
            filters &= Q(user_role=role)
        if plan:
            filters &= Q(plan=plan)
        if status_filter:
            filters &= Q(status=status_filter)

        users = Subuser.objects.filter(filters).order_by('id')  # Ensure consistent order for pagination

        # Check if page_size is -1 to fetch all users
        if page_size == -1:
            serializer = ListSubUsersSerializer(users, many=True)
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
        serializer = ListSubUsersSerializer(paginated_users, many=True)
        return Response({
            'userData': serializer.data,
            'total_count': total_count,
            'page': paginated_users.number,
            'pages': paginator.num_pages
        }, status=status.HTTP_200_OK)
