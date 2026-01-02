from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated

# Import models and serializers for each specific employee role
from Boarding.models import Boarder
from Daycare.models import DaycareTaker
from Grooming.models import Groomer
from PetSitterList.models import PetSitter
from ServiceProvider.models import MainUser
from Training.models import Trainer
from Veterinary.models import Veterinarian
from Walking.models import Walker

from Boarding.Boarder_list.serializers import BoarderListSerializer
from Daycare.dayCareTaker.serializers import DaycareTakerSerializer
from Grooming.Groomer_list.serializers import GroomerListSerializer
from PetSitterList.serializers import PetSitterSerializer
from Training.Trainer_list.serializers import TrainerListSerializer
from Veterinary.veterinarian_list.serializers import VeterinarianListSerializer
from Walking.walker.serializers import WalkerSerializer
from SuperAdmin.permissions import IsAuthenticatedOrSuperAdmin, IsSuperAdmin, IsSuperAdminOrActiveMainUser, IsSuperAdminOrVerifiedMainUser



# Mapping of role to specific models and serializers
ROLE_MODEL_MAP = {
    'boarder': (Boarder, BoarderListSerializer),
    'dayCaretaker': (DaycareTaker, DaycareTakerSerializer),
    'groomer': (Groomer, GroomerListSerializer),
    'petSitter': (PetSitter, PetSitterSerializer),
    'trainer': (Trainer, TrainerListSerializer),
    'veterinarian': (Veterinarian, VeterinarianListSerializer),
    'walker': (Walker, WalkerSerializer),
}


class AddServiceEmployeeAPIView(APIView):
    permission_classes=[AllowAny]
    """
    API view to add a new employee directly to the specific service table based on role.
    """
    def post(self, request):
        role = request.data.get('role')  # Get the role from request data
        mainUserId = request.query_params.get('userId')
        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        # if role not in ROLE_MODEL_MAP:
        #     raise ValidationError(f"Invalid role: {role}")
        if role not in ROLE_MODEL_MAP:
            return Response(
                {"error": f"Invalid role: {role}. Valid roles are {list(ROLE_MODEL_MAP.keys())}."},
                status=status.HTTP_400_BAD_REQUEST
            )

        model_class, serializer_class = ROLE_MODEL_MAP.get(role)
        if model_class and serializer_class:
            # Use the appropriate serializer for the specific table
            specific_serializer = serializer_class(data=request.data, context={'user': user})
            if specific_serializer.is_valid():
                # Save the employee directly in the specific table
                specific_serializer.save()
                return Response({"message": f"{role.capitalize()} added successfully."}, status=status.HTTP_201_CREATED)
            else:
                return Response(specific_serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({"error": "Invalid role."}, status=status.HTTP_400_BAD_REQUEST)


class UpdateServiceEmployeeAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request):
        pk = request.query_params.get('pk')
        role = request.data.get('role')
        mainUserId = request.query_params.get('userId')
        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        if role not in ROLE_MODEL_MAP:
            return Response(
                {'error': f"Invalid role: {role}. Valid roles are {list(ROLE_MODEL_MAP.keys())}."},
                status=status.HTTP_400_BAD_REQUEST
            )
        model_class, serializer_class = ROLE_MODEL_MAP.get(role)

        try:
            employee = model_class.objects.get(pk=pk, user=user)
        except model_class.DoesNotExist:
            return Response({'error': "Employee not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = serializer_class(employee, data=request.data, partial=True, context={'user': user})

        if serializer.is_valid():
            serializer.save()
            return Response({'message': f"{role.capitalize()} updated successfully."},
                            status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class FetchAllServiceEmployeesData(APIView):
    permission_classes=[IsAuthenticatedOrSuperAdmin]
    
    def post(self, request):
        mainUserId = request.query_params.get('userId')
        page_size = int(request.data.get('page_size', 10))  # Default page_size is 10
        page = int(request.data.get('page', 1))

        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        # Querying all relevant models for the user
        dayCare = DaycareTaker.objects.filter(user=user).order_by('-createdAt')
        boarder = Boarder.objects.filter(user=user).order_by('-createdAt')
        groomer = Groomer.objects.filter(user=user).order_by('-createdAt')
        petSitter = PetSitter.objects.filter(user=user).order_by('-createdAt')
        trainer = Trainer.objects.filter(user=user).order_by('-createdAt')
        walker = Walker.objects.filter(user=user).order_by('-createdAt')
        veterinarian = Veterinarian.objects.filter(user=user).order_by('-createdAt')

        # Serialize the data
        dayCareSerializer = DaycareTakerSerializer(dayCare, many=True, context={'user': user})
        boarderSerializer = BoarderListSerializer(boarder, many=True, context={'user': user})
        groomingSerializer = GroomerListSerializer(groomer, many=True, context={'user': user})
        petSitterSerializer = PetSitterSerializer(petSitter, many=True, context={'user': user})
        trainerSerializer = TrainerListSerializer(trainer, many=True, context={'user': user})
        walkerSerializer = WalkerSerializer(walker, many=True, context={'user': user})
        veterinarianSerializer = VeterinarianListSerializer(veterinarian, many=True, context={'user': user})

        # Combining all serialized data into one list (unpaginated)
        all_employees = (
                dayCareSerializer.data +
                groomingSerializer.data +
                boarderSerializer.data +
                petSitterSerializer.data +
                trainerSerializer.data +
                walkerSerializer.data +
                veterinarianSerializer.data
        )

        # If no pagination is required, return all employees data
        if page_size == -1:
            return Response({
                'dayCare': dayCareSerializer.data,
                'grooming': groomingSerializer.data,
                'boarding': boarderSerializer.data,
                'petSitter': petSitterSerializer.data,
                'trainer': trainerSerializer.data,
                'walker': walkerSerializer.data,
                'veterinary': veterinarianSerializer.data,
                'employees': all_employees,
                'total_count': len(all_employees),
                'page': 1,
                'page_size': len(all_employees)
            }, status=status.HTTP_200_OK)

        # Paginator for all employees
        paginator = Paginator(all_employees, page_size)
        total_count = paginator.count
        try:
            paginated_employees = paginator.page(page)
        except PageNotAnInteger:
            paginated_employees = paginator.page(1)
        except EmptyPage:
            paginated_employees = paginator.page(paginator.num_pages)

        return Response({
            'dayCare': dayCareSerializer.data,
            'grooming': groomingSerializer.data,
            'boarding': boarderSerializer.data,
            'petSitter': petSitterSerializer.data,
            'trainer': trainerSerializer.data,
            'walker': walkerSerializer.data,
            'veterinary': veterinarianSerializer.data,
            'all_employees': paginated_employees.object_list,  # Paginated data
            'total_count': total_count,
            'page': page,
            'page_size': page_size
        }, status=status.HTTP_200_OK)


class DeleteServiceEmployeeAPIView(APIView):
    permission_classes=[AllowAny]
    """
    API view to delete an employee from any service table based on employee ID only.
    """
    def post(self, request):
        pk = request.data.get('id')
        mainUserId = request.query_params.get('userId')
        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        if not pk:
            return Response(
                {'error': "The 'id' field is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Iterate over all models in ROLE_MODEL_MAP to find and delete the employee by ID
        for role, (model_class, _) in ROLE_MODEL_MAP.items():
            try:
                # Attempt to retrieve the employee with the provided ID
                employee = model_class.objects.get(pk=pk, user=user)
                employee.delete()
                return Response({'message': f"Employee from {role.capitalize()} deleted successfully."},
                                status=status.HTTP_204_NO_CONTENT)
            except model_class.DoesNotExist:
                continue  # If not found in this model, continue to the next

        # If no employee with the given ID was found in any table
        return Response({'error': "Employee not found in any service."}, status=status.HTTP_404_NOT_FOUND)


class FetchServiceEmployeeByRoleAPIView(APIView):
    permission_classes=[AllowAny]
    """
    API view to fetch all employees or a specific employee based on role and optional employee ID.
    """

    def get(self, request, role, pk=None):
        mainUserId = request.query_params.get('userId')
        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        if role not in ROLE_MODEL_MAP:
            return Response(
                {'error': f"Invalid role: {role}. Valid roles are {list(ROLE_MODEL_MAP.keys())}."},
                status=status.HTTP_400_BAD_REQUEST
            )

        model_class, serializer_class = ROLE_MODEL_MAP.get(role)

        if pk:
            # Fetch specific employee by ID
            try:
                employee = model_class.objects.get(pk=pk, user=user)
            except model_class.DoesNotExist:
                return Response({"error": "Employee not found."}, status=status.HTTP_404_NOT_FOUND)

            serializer = serializer_class(employee)
            return Response(serializer.data, status=status.HTTP_200_OK)

        # Fetch all employees for the specified role
        employees = model_class.objects.filter(user=user)
        serializer = serializer_class(employees, many=True, context={'user': user})
        return Response(serializer.data, status=status.HTTP_200_OK)


class SwitchEmployeeStatusesAPIView(APIView):
    permission_classes=[AllowAny]
    def post(self, request):
        pk = request.data.get('pk')
        role = request.data.get('role')
        employeeStatus = request.data.get('status')
        blocked = request.data.get('blocked')
        mainUserId = request.query_params.get('userId')
        if not mainUserId:
            return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

        if role not in ROLE_MODEL_MAP:
            return Response(
                {'error': f"Invalid role: {role}. Valid roles are {list(ROLE_MODEL_MAP.keys())}."},
                status=status.HTTP_400_BAD_REQUEST
            )
        model_class, serializer_class = ROLE_MODEL_MAP.get(role)

        try:
            employee = model_class.objects.get(pk=pk, user=user)
        except model_class.DoesNotExist:
            return Response({'error': "Employee not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = serializer_class(employee, data=request.data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
