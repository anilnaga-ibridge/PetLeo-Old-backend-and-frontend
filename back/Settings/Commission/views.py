from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated

from ServiceProvider.models import MainUser
from ..models import Commission
from .serializers import CommissionSerializer
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed


class AddNewCommission(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        title = request.data.get('title')
        commission_value = request.data.get('commission_value')
        commissionType = request.data.get('commissionType')
        type = request.data.get('type')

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

        # Check if a Commission with the given title already exists
        if Commission.objects.filter(title=title, user=user).exists():
            return Response(
                {"error": "Commission Title already exists."},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = CommissionSerializer(data=request.data, context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        # Return validation errors if serializer is not valid
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateCommission(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request, *args, **kwargs):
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
            return Response({'error': 'User ID is required in query parameters.'},
                            status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
        commission = Commission.objects.get(id=pk, user=user)
        serializer = CommissionSerializer(commission, data=request.data, partial=True, context={'user': user})

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteCommission(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request, *args, **kwargs):
        id = request.query_params.get('pk')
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
        commission = Commission.objects.get(pk=id, user=user)
        commission.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class FetchAllCommissions(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        page_size = int(request.data.get('page_size', -1))
        page = int(request.data.get('page', 1))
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
        commission = Commission.objects.filter(user=user).order_by('title')

        serializer = CommissionSerializer(commission, many=True, context={'user': user})

        
        if page_size == -1:
            commission_serializer_data = serializer.data
            return Response({
                'results': commission_serializer_data,
                'total_count': commission.count(),
                'page': 1,
                'pages': 1
            }, status=status.HTTP_200_OK)
        
        paginator = Paginator(commission, page_size)
        total_count = paginator.count
        try:
            paginator_commission = paginator.page(page)
        except PageNotAnInteger:
            paginator_commission = paginator.page(1)
        except EmptyPage:
            paginator_commission = paginator.page(paginator.num_pages)
        
        paginator_commission_serializer = CommissionSerializer(paginator_commission, many=True,  context={'user': user})
        paginator_commission_data = paginator_commission_serializer.data

        return Response({
            'results': paginator_commission_data,
            'total_count': total_count,
            'pages': paginator.num_pages,
            'page': page}, status=status.HTTP_200_OK)


class FetchCommissionById(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request, *args, **kwargs):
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
        commission = Commission.objects.get(pk=pk, user=user)
        serializer = CommissionSerializer(commission, context={'user': user})
        return Response(serializer.data, status=status.HTTP_200_OK)

