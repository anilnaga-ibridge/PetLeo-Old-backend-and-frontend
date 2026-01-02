from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q

from .serializers import ServicesSerializer, ChildServicesSerializer
from .models import Services, ChildServices


class CreateDynamicServiceAPI(APIView):
    def post(self, request):
        name =  request.data.get('name')
        display = request.data.get('display')
        
        if not name and not display:
            return Response({'error': 'Must provide Name and Value!'}, status=status.HTTP_400_BAD_REQUEST)
        
        if Services.objects.filter(name=name, display=display).exists():
              return Response({'error': 'A name and display with these already exist. Please try something new!'}, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = ServicesSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Service Created Successfully',
                'results': serializer.data,
                             }, status=status.HTTP_201_CREATED)
        return Response({'error': 'Error Creating the Service. Please try again!'}, status=status.HTTP_400_BAD_REQUEST)
    

class UpdateDynamicServiceAPI(APIView):
    def post(self, request):
        serviceId = request.query_params.get('pk')
        name = request.data.get('name')
        display = request.data.get('display')
        
        try:
            service = Services.objects.get(pk=serviceId)
        except Services.DoesNotExist:
            return Response({'error': 'Service not found!'}, status=status.HTTP_400_BAD_REQUEST)
        
        if Services.objects.filter(name=name, display=display).exclude(pk=serviceId).exists():
           return Response({'error': 'Name or value already in use! Please try again with new one.'}, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = ServicesSerializer(service, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

class FetchAllDynamicServices(APIView):
    def post(self, req):
        page_size = int(req.data.get('page_size', -1))
        page = int(req.data.get('page', 1))

        # Applying filters
        filters = Q()

        # user_serializer = MainUserSerializer(user)
        services = Services.objects.all().order_by('-created_at')
        serializer = ServicesSerializer(services, many=True)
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

        paginator_services_serializer = ServicesSerializer(paginator_services, many=True)
        paginator_services_data = paginator_services_serializer.data
        return Response({
            'results': paginator_services_data,
            'total_count': total_count,
            'pages': paginator.num_pages,
            'page': page
        }, status=status.HTTP_200_OK)


class DeleteServiceByIdAPI(APIView):
    def post(self, req):
        serviceId = req.query_params.get('pk')
        
        try:
            service = Services.objects.get(pk=serviceId)
        except Services.DoesNotExist:
            return Response({'error': 'Service Not found.'}, status=status.HTTP_400_BAD_REQUEST)
        
        service.delete()
        return Response({'message': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)
    