from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q

from .serializers import ChildServicesSerializer
from DynamicService.models import ChildServices, Services


class CreateChildServiceAPIView(APIView):
    def post(self, request, *args, **kwargs):
        service_id = request.query_params.get('service')  # Get from URL query params

        if not service_id:
            return Response({"error": "Service ID is required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            service = Services.objects.get(id=service_id)
        except Services.DoesNotExist:
            return Response({"error": "Service not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = ChildServicesSerializer(data=request.data, context={"request": request})
        if serializer.is_valid():
            serializer.save(service=service)  # Explicitly set the service
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdateDynamicChildServiceAPI(APIView):
    def post(self, request):
        childServiceId = request.query_params.get('pk')
        name = request.data.get('name')
        value = request.data.get('value')
        
        try:
            service = ChildServices.objects.get(pk=childServiceId)
        except ChildServices.DoesNotExist:
            return Response({'error': 'Service not found!'}, status=status.HTTP_400_BAD_REQUEST)
        
        if ChildServices.objects.filter(name=name, value=value).exclude(pk=childServiceId).exists():
           return Response({'error': 'Name or value already in use! Please try again with new one.'}, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = ChildServicesSerializer(service, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

class FetchAllDynamicChildServices(APIView):
    def post(self, req):
        page_size = int(req.data.get('page_size', -1))
        page = int(req.data.get('page', 1))

        # Applying filters
        filters = Q()

        # user_serializer = MainUserSerializer(user)
        services = ChildServices.objects.all().order_by('-created_at')
        serializer = ChildServicesSerializer(services, many=True)
        if page_size == -1:
            service_serializer_data = serializer.data
            return Response({
                'results': service_serializer_data,
                'total_count': services.count(),
                'page': 1,
                'pages': 1
            }, status=status.HTTP_200_OK)

        paginator = Paginator(services, page_size)
        total_count = paginator.count
        try:
            paginator_services = paginator.page(page)
        except PageNotAnInteger:
            paginator_services = paginator.page(1)
        except EmptyPage:
            paginator_services = paginator.page(paginator.num_pages)

        paginator_services_serializer = ChildServicesSerializer(paginator_services, many=True)
        paginator_services_data = paginator_services_serializer.data
        return Response({
            'results': paginator_services_data,
            'total_count': total_count,
            'pages': paginator.num_pages,
            'page': page
        }, status=status.HTTP_200_OK)


class DeleteChildServiceByIdAPI(APIView):
    def post(self, req):
        childServiceId = req.query_params.get('pk')
        
        try:
            service = ChildServices.objects.get(pk=childServiceId)
        except ChildServices.DoesNotExist:
            return Response({'error': 'Service Not found.'}, status=status.HTTP_400_BAD_REQUEST)
        
        service.delete()
        return Response({'message': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)
    