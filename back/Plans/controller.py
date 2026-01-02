from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from .models import Plans
from StaticServices.models import ChildServices, Services
from .serializers import PlanSerializer


# from RolesAndPermissions.models import Roles

# Plan CRUD operations
# class PlanListCreateView(APIView):
#     # permission_classes = [AllowAny]

#     def post(self, request):
#         print('request.data', request.data)
#         title = request.data.get('title')
#         sub_title = request.data.get('sub_title')
#         serializer = PlanSerializer(data=request.data)
#         print('serializer.is', serializer.is_valid())
#         print('serializer.err', serializer.errors)
        
#         if serializer.is_valid():
           
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_201_CREATED)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# class PlanListCreateView(APIView):
#     """
#     API view to handle creating a new plan.
#     """

#     def post(self, request, *args, **kwargs):
#         print('request.data', request.data)
#         serializer = PlanSerializer(data=request.data)
#         print('serializer', serializer)
#         print('serializer.is_valid', serializer.is_valid())
#         print('serializer.errors', serializer.errors)
#         if serializer.is_valid():
#             # services = request.data.get('services', [])

#             # if not services:
#             #     return Response({"error": "At least one service must be selected."}, status=status.HTTP_400_BAD_REQUEST)

#             # # Fetch related child services based on the provided service IDs
#             # child_services_to_add = []
#             # for service_id in services:
#             #     service = Services.objects.filter(id=service_id).first()
#             #     if service:
#             #         child_services_to_add.extend(service.permissions.all().values_list('id', flat=True))

#             # if not child_services_to_add:
#             #     return Response({"error": "No child services found for the selected services."}, status=status.HTTP_400_BAD_REQUEST)

#             # # Remove duplicates from the child services list
#             # child_services_to_add = list(set(child_services_to_add))
#             # request.data['child_services'] = child_services_to_add

#             plan = serializer.save()

#             # for child_service_id in child_services_to_add:
#             #     try:
#             #         child_service = ChildServices.objects.get(id=child_service_id)
#             #         PlanChildServicePermission.objects.create(
#             #             plan=plan,
#             #             child_service=child_service,
#             #             service=child_service.service
#             #         )
#             #     except ChildServices.DoesNotExist:
#             #         # Handle the case where a child service is not found
#             #         continue

#             return Response(serializer.data, status=status.HTTP_201_CREATED)

#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PlanListCreateView(APIView):
    
    def post(self, request):
        data = request.data
        roles_ids = data.pop('roles', [])
        
        # Create a new plan
        serializer = PlanSerializer(data=data)
        if serializer.is_valid():
            plan = serializer.save()
            
            # Link roles to the plan
            roles = Plans.objects.filter(id__in=roles_ids)
            plan.roles.add(*roles)
            
            return Response({
                'message': 'Plan created successfully.',
                'plan': serializer.data,
                'roles_assigned': [role.role_name for role in roles]
            }, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UpdatePlanView(APIView):
    # permission_classes = [AllowAny]

    def post(self, request):
        pk = request.query_params.get('pk')
        try:
            plan = Plans.objects.get(pk=pk)
        except Plans.DoesNotExist:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        
        serializer = PlanSerializer(plan, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

  
class DeletePlanView(APIView):
    def delete(self, request, pk):
        try:
            plan = Plans.objects.get(pk=pk)
        except Plans.DoesNotExist:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        plan.delete()
        return Response({"detail": "Deleted successfully."}, status=status.HTTP_204_NO_CONTENT)


class FetchAllPlansView(APIView):
    def post(self, request):
        try:
            plans = Plans.objects.all()  # Fetching all plans
        except Plans.DoesNotExist:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        
        # Check if the request is for fetching data or updating
        if 'update' in request.data:  # Assume there’s a flag or condition for updates
            try:
                plan_id = request.data.get('id')
                plan_instance = Plans.objects.get(id=plan_id)
            except Plans.DoesNotExist:
                return Response({"detail": "Plan not found."}, status=status.HTTP_404_NOT_FOUND)
            
            serializer = PlanSerializer(plan_instance, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        # If fetching data
        serializer = PlanSerializer(plans, many=True)  # Use many=True for querysets
        return Response(serializer.data)


# UserType CRUD operations
# class UserTypeListCreateView(APIView):
#     permission_classes = [AllowAny]

#     def get(self, request):
#         user_types = UserType.objects.all()
#         serializer = UserTypeSerializer(user_types, many=True)
#         return Response(serializer.data)

#     def post(self, request):
#         serializer = UserTypeSerializer(data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_201_CREATED)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# class UserTypeDetailView(APIView):
#     permission_classes = [AllowAny]

#     def get(self, request, pk):
#         try:
#             user_type = UserType.objects.get(pk=pk)
#         except UserType.DoesNotExist:
#             return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
#         serializer = UserTypeSerializer(user_type)
#         return Response(serializer.data)

#     def put(self, request, pk):
#         try:
#             user_type = UserType.objects.get(pk=pk)
#         except UserType.DoesNotExist:
#             return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

#         serializer = UserTypeSerializer(user_type, data=request.data, partial=True)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#     def delete(self, request, pk):
#         try:
#             user_type = UserType.objects.get(pk=pk)
#         except UserType.DoesNotExist:
#             return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
#         user_type.delete()
#         return Response({"detail": "Deleted successfully."}, status=status.HTTP_204_NO_CONTENT)


# PlanChildServicePermission CRUD operations
# class PlanChildServicePermissionListCreateView(APIView):
#     permission_classes = [AllowAny]

#     def get(self, request):
#         permissions = PlanChildServicePermission.objects.all()
#         serializer = PlanChildServicePermissionSerializer(permissions, many=True)
#         return Response(serializer.data)

#     def post(self, request):
#         serializer = PlanChildServicePermissionSerializer(data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_201_CREATED)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# class PlanChildServicePermissionDetailView(APIView):
#     permission_classes = [AllowAny]

#     def get(self, request, pk):
#         try:
#             permission = PlanChildServicePermission.objects.get(pk=pk)
#         except PlanChildServicePermission.DoesNotExist:
#             return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
#         serializer = PlanChildServicePermissionSerializer(permission)
#         return Response(serializer.data)

#     def put(self, request, pk):
#         try:
#             permission = PlanChildServicePermission.objects.get(pk=pk)
#         except PlanChildServicePermission.DoesNotExist:
#             return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

#         serializer = PlanChildServicePermissionSerializer(permission, data=request.data, partial=True)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#     def delete(self, request, pk):
#         try:
#             permission = PlanChildServicePermission.objects.get(pk=pk)
#         except PlanChildServicePermission.DoesNotExist:
#             return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
#         permission.delete()
#         return Response({"detail": "Deleted successfully."}, status=status.HTTP_204_NO_CONTENT)


# UserTypePlan CRUD operations
# class UserTypePlanListCreateView(APIView):
#     permission_classes = [AllowAny]

#     def get(self, request):
#         user_type_plans = UserTypePlan.objects.all()
#         serializer = UserTypePlanSerializer(user_type_plans, many=True)
#         return Response(serializer.data)

#     def post(self, request):
#         serializer = UserTypePlanSerializer(data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_201_CREATED)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# class UserTypePlanDetailView(APIView):
#     permission_classes = [AllowAny]

#     def get(self, request, pk):
#         try:
#             user_type_plan = UserTypePlan.objects.get(pk=pk)
#         except UserTypePlan.DoesNotExist:
#             return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
#         serializer = UserTypePlanSerializer(user_type_plan)
#         return Response(serializer.data)

#     def put(self, request, pk):
#         try:
#             user_type_plan = UserTypePlan.objects.get(pk=pk)
#         except UserTypePlan.DoesNotExist:
#             return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

#         serializer = UserTypePlanSerializer(user_type_plan, data=request.data, partial=True)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#     def delete(self, request, pk):
#         try:
#             user_type_plan = UserTypePlan.objects.get(pk=pk)
#         except UserTypePlan.DoesNotExist:
#             return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
#         user_type_plan.delete()
#         return Response({"detail": "Deleted successfully."}, status=status.HTTP_204_NO_CONTENT)

#------------------------------------------------------------------------------------------------------
from rest_framework import serializers
from .models import Plan

class PlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plan
        fields = ['id', 'title', 'sub_title', 'description', 'status', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']

# class ChildServicesSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = ChildServices
#         fields = "__all__"

# class ServicesSerializer(serializers.ModelSerializer):
#     child_services = ChildServicesSerializer(many=True)

#     class Meta:
#         model = Services
#         fields = ['id', 'name', 'display', 'child_services']

# class PlanChildServicePermissionSerializer(serializers.ModelSerializer):
#     service = serializers.SerializerMethodField()
#     child_service = ChildServicesSerializer()

#     class Meta:
#         model = PlanChildServicePermission
#         fields = ['child_service', 'can_view', 'can_view_globally', 'can_create', 'can_edit', 'can_delete', 'service']
    
#     def get_service(self, obj):
#         return obj.service.name
        

# class PlandServicePermissionSerializer(serializers.ModelSerializer):
#     service = serializers.SerializerMethodField()
#     # child_service = ChildServicesSerializer()

#     class Meta:
#         model = PlanChildServicePermission
#         fields = ['can_view', 'can_view_globally', 'can_create', 'can_edit', 'can_delete', 'service']

# class PlanSerializer(serializers.ModelSerializer):
#     # service = serializers.SerializerMethodField()
#     # child_services = PlanChildServicePermissionSerializer(many=True)
#     services = serializers.PrimaryKeyRelatedField(queryset=Services.objects.all(), many=True)
#     child_services = serializers.PrimaryKeyRelatedField(queryset=ChildServices.objects.all(), many=True)


#     class Meta:
#         model = Plan
#         fields = ['id', 'title', 'sub_title', 'description', 'status', 'created_at', 'updated_at', 'child_services', 'services']

#     def create(self, validated_data):
#         child_services_data = validated_data.pop('child_services')
#         plan = Plan.objects.create(**validated_data)
#         for child_service_data in child_services_data:
#         # Extract the child_service ID from the data and fetch the instance
#             child_service_instance = child_service_data.pop('child_service')
#             child_service_obj = ChildServices.objects.get(id=child_service_instance['id'])
#             PlanChildServicePermission.objects.create(plan=plan, child_service=child_service_obj, **child_service_data)
#         return plan

#     def update(self, instance, validated_data):
#         # Extract child services
#         child_services_data = validated_data.pop('child_services', [])

#         for child_service_data in child_services_data:
#             child_service_instance = child_service_data.get('child_service')

#             if child_service_instance and 'id' in child_service_instance:
#                 child_service_obj = ChildServices.objects.get(id=child_service_instance['id'])
#                 PlanChildServicePermission.objects.create(plan=instance, child_service=child_service_obj, **child_service_data)
#             else:
#                 raise serializers.ValidationError("ChildService ID is required.")

#         # Proceed with updating other fields...
#         return super().update(instance, validated_data)


# class PlanSerializer(serializers.ModelSerializer):
#     # services = serializers.PrimaryKeyRelatedField(queryset=Services.objects.all(), many=True)
#     # child_services = serializers.PrimaryKeyRelatedField(queryset=ChildServices.objects.all(), many=True, required=False)

#     class Meta:
#         model = Plan
#         fields = ['id', 'title', 'sub_title', 'description', 'status']
#         read_only_fields = ['created_at', 'updated_at']

    # def create(self, validated_data):
    #     services_data = validated_data.pop('services', [])
    #     child_services_data = validated_data.pop('child_services', [])

    #     plan = Plan.objects.create(**validated_data)

    #     for service in services_data:
    #         plan.services.add(service)

    #     for child_service_id in child_services_data:
    #         child_service = ChildServices.objects.get(id=child_service_id)
    #         PlanChildServicePermission.objects.create(
    #             plan=plan,
    #             child_service=child_service,
    #             service=child_service.service
    #         )

    #     return plan

    # def update(self, instance, validated_data):
    #     services_data = validated_data.pop('services', None)
    #     child_services_data = validated_data.pop('child_services', None)

    #     if services_data is not None:
    #         instance.services.set(services_data)

    #     if child_services_data is not None:
    #         instance.child_services.set(child_services_data)

    #         PlanChildServicePermission.objects.filter(plan=instance).delete()
    #         for child_service_id in child_services_data:
    #             child_service = ChildServices.objects.get(id=child_service_id)
    #             PlanChildServicePermission.objects.create(
    #                 plan=instance,
    #                 child_service=child_service,
    #                 service=child_service.service
    #             )

    #     return super().update(instance, validated_data)


# class UserTypeSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = UserType
#         fields = ['id', 'name', 'description', 'created_at', 'updated_at']

# class UserTypePlanSerializer(serializers.ModelSerializer):
#     user_type = UserTypeSerializer()
#     plan = PlanSerializer()

#     class Meta:
#         model = UserTypePlan
#         fields = ['user_type', 'plan']