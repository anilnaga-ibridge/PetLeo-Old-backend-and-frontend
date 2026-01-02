from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from ServiceProvider.models import MainUser
from Customers.models import Customer, Pet
from Prescription.models import Prescription, PrescriptionModuleValue
from Prescription.serializers import PrescriptionSerializer

from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.shortcuts import get_object_or_404
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed

class PrescriptionCreateAPIView(APIView):
    permission_classes = [AllowAny]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes

    def post(self, request):
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            admin_id = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)
        # admin_id = request.data.get('userId')
        owner_id = request.data.get('owner_id')
        patient_id = request.data.get('patientId')
        
        if not admin_id:
            return Response({'error': 'Admin Id missing.'}, status=status.HTTP_400_BAD_REQUEST)
        
        if not owner_id:
            return Response({'error': 'patient-owner Id missing.'}, status=status.HTTP_400_BAD_REQUEST)
        
        if not patient_id:
            return Response({'error': 'patient Id missing.'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            admin = MainUser.objects.get(id=admin_id)
        except MainUser.DoesNotExist:
            return Response({'error': 'Invalid Admin.'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            owner = Customer.objects.get(id=owner_id)
        except Customer.DoesNotExist:
             return Response({'error': 'Invalid pet`s owner.'}, status=status.HTTP_400_BAD_REQUEST)
         
        try:
             patient = Pet.objects.get(id=owner_id)
        except Pet.DoesNotExist:
            return Response({'error': 'Invalid Pet.'}, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = PrescriptionSerializer(data=request.data)
        
        if serializer.is_valid():
            modules_data = serializer.validated_data.pop('modules', [])
            prescription = Prescription.objects.create(**serializer.validated_data)

            for module_data in modules_data:
                PrescriptionModuleValue.objects.create(
                    prescription=prescription,
                    module_key=module_data['module_key'],
                    selected_values=module_data['selected_values']
                )

            response_serializer = PrescriptionSerializer(prescription)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PrescriptionUpdateAPIView(APIView):
    permission_classes = [AllowAny]
    # allow_superadmin_unauthenticated = True
    # permission_classes = [AllowSuperAdminOrAuthenticated]
    # cache_timeout = 60 * 15  # 15 minutes
    
    def put(self, request, id):
        prescription = get_object_or_404(Prescription, id=id)
        serializer = PrescriptionSerializer(prescription, data=request.data)

        if serializer.is_valid():
            modules_data = serializer.validated_data.pop('modules', [])

            for attr, value in serializer.validated_data.items():
                setattr(prescription, attr, value)
            prescription.save()

            # Update or create module values
            for module_data in modules_data:
                PrescriptionModuleValue.objects.update_or_create(
                    prescription=prescription,
                    module_key=module_data['module_key'],
                    defaults={'selected_values': module_data['selected_values']}
                )

            response_serializer = PrescriptionSerializer(prescription)
            return Response(response_serializer.data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# class PrescriptionCreateAPIView(APIView):
#     def post(self, request):
#         print('req.data', request.data)
#         serializer = PrescriptionSerializer(data=request.data)
#         print('serializer:', serializer)
#         print('serializer.is_valid():', serializer.is_valid())
#         print('serializer.errs:', serializer.errors)
#         if serializer.is_valid():
#             serializer.save()
#             return Response({
#                 "message": "Prescription created successfully",
#                 "data": serializer.data
#             }, status=status.HTTP_201_CREATED)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# class PrescriptionUpdateAPIView(APIView):
#     def put(self, request, pk):
#         try:
#             prescription = Prescription.objects.get(pk=pk)
#         except Prescription.DoesNotExist:
#             return Response({"error": "Prescription not found"}, status=status.HTTP_404_NOT_FOUND)

#         serializer = PrescriptionSerializer(prescription, data=request.data, partial=True)
#         if serializer.is_valid():
#             serializer.save()
#             return Response({
#                 "message": "Prescription updated successfully",
#                 "data": serializer.data
#             }, status=status.HTTP_200_OK)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# class CreatePrescriptionView(APIView):
#     def post(self, request):
#         print('req.data:', request.data)
#         serializer = PrescriptionSerializer(data=request.data)
#         print('serializer:', serializer)
#         print('serializer.is_valid():', serializer.is_valid())
#         print('serializer.err:', serializer.errors)
#         if serializer.is_valid():
#             prescription = serializer.save()
#             return Response(PrescriptionSerializer(prescription).data, status=status.HTTP_201_CREATED)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# class    writePrescription(APIView):
#     def delete_expired_tokens(self):
#         expired_tokens = Customer.objects.filter(reset_password_expiry__lt=timezone.now())
#         expired_count = expired_tokens.count()
#         expired_tokens.update(reset_password_token=None, reset_password_expiry=None)
#         if expired_count > 0:
#             print(f"Deleted {expired_count} expired tokens")

#     def generate_user_token(self, admin):
#         refresh = RefreshToken.for_user(admin)
#         access_token = str(refresh.access_token)
#         bearer_token = f"Bearer {access_token}"
#         admin.token = bearer_token
#         admin.save()
#         return bearer_token

#     # def send_password_reset_link(self, email, token, fullname):
#     #     password_reset_url = f"http://http://petleo.com:3002/serviceprovider/subuser/reset-password-v2/?token={token}"
#     #     subject = "Create Your Password"
#     #     message = f'Hello {fullname},\n\nPlease create your password using the link below:\n\n{password_reset_url}\n\nThank you!'
#     #     from_email = 'noreply@example.com'
#     #     recipient_list = [email]

#     #     send_mail(subject, message, from_email, recipient_list, fail_silently=False)

#     def post(self, request, *args, **kwargs):
#         adminId = request.data.get('userId')
#         patientId = request.data.get('patientId') # pet
#         ownerId = request.data.get('ownerId') # customer
#         advice = request.data.get('advice', [])
#         complaint = request.data.get('complaint', [])
#         diagnosis = request.data.get('diagnosis', [])
#         medicine = request.data.get('medicine', [])
#         medicine_instruction = request.data.get('medicineInstruction', [])
#         medicine_dosage = request.data.get('medicineDosage', [])
#         historyAndExamination = request.data.get('historyAndExamination', [])
        
        

#         if not adminId:
#             return Response({'error': 'Missing User-Id.'}, status=status.HTTP_400_BAD_REQUEST)
#         if not patientId:
#             return Response({'error': 'Missing Patient-Id.'}, status=status.HTTP_400_BAD_REQUEST)
#         if not ownerId:
#             return Response({'error': 'Missing Owner-Id.'}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             admin = MainUser.objects.get(id=adminId)
#         except MainUser.DoesNotExist:
#             return Response({'error': 'Invalid Admin.'}, status=status.HTTP_404_NOT_FOUND)
        
#         try:
#             owner = Customer.objects.get(id=ownerId)
#         except Customer.DoesNotExist:
#             return Response({'error': 'Invalid Owner'}, status=status.HTTP_404_NOT_FOUND)
        
#         try:
#             patient = Pet.objects.get(id=patientId)
#         except Pet.DoesNotExist:
#             return Response({'error': 'Invalid Pet'}, status=status.HTTP_404_NOT_FOUND)
            
#         try:
#             prescription = Prescription.objects.get(admin=admin, owner=owner, patient=patient)
#             prescription.save()
#             # token = get_random_string(length=32)
#             # self.send_password_reset_link(owner.email, token, owner.fullName)

#             response_data = PrescriptionCreateSerializer(owner).data
#             return Response({
#                 'message': 'A link to create your password has been sent to your email.',
#                 'userData': response_data,
#                 'userAbilities': [{"action": "manage", "subject": "all"}]
#             }, status=status.HTTP_200_OK)
#         except Prescription.DoesNotExist:
#             serializer = PrescriptionCreateSerializer(data=request.data, context={'admin': admin})
#             if serializer.is_valid():
#                 prescription = serializer.save()
#                 # token = get_random_string(length=32)
#                 # prescription.reset_password_token = token
#                 # prescription.reset_password_expiry = timezone.now() + timedelta(hours=1)
#                 prescription.save()
#                 # self.send_password_reset_link(email, token, customer.fullName)

#                 response_data = PrescriptionCreateSerializer(prescription).data
#                 return Response({'prescriptionData': response_data}, status=status.HTTP_201_CREATED)
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# class UpdateCustomerAPIView(APIView):
#     def post(self, request):
#         id = request.data.get('id')
#         adminId = request.data.get('userId')

#         if not adminId:
#             return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             admin = MainUser.objects.get(id=adminId)
#         except MainUser.DoesNotExist:
#             return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
#         try:
#             customer = Customer.objects.get(pk=id, admin=admin)
#         except Customer.DoesNotExist:
#             return Response({'error': 'customer`s Id Not found.'}, status=status.HTTP_404_NOT_FOUND)

#         email = request.data.get('email')
#         contact = request.data.get('contact')

#         if Customer.objects.filter(email=email).exclude(pk=id).exists():
#             return Response({'error': 'Email already in use.'}, status=status.HTTP_400_BAD_REQUEST)

#         if Customer.objects.filter(contact=contact).exclude(pk=id).exists():
#             return Response({'error': 'Contact number already in use.'}, status=status.HTTP_400_BAD_REQUEST)

#         serializer = CustomerSerializer(customer, data=request.data, partial=True, context={'admin': admin})
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_200_OK)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# class DeleteCustomerAPIView(APIView):
#     def post(self, request):
#         id = request.data.get('id')
#         adminId = request.data.get('userId')

#         if not adminId:
#             return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             admin = MainUser.objects.get(id=adminId)
#         except MainUser.DoesNotExist:
#             return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
#         try:
#             customer = Customer.objects.get(pk=id, admin=admin)
#         except Customer.DoesNotExist:
#             return Response({'error': 'Customer Not found.'}, status=status.HTTP_404_NOT_FOUND)

#         customer.delete()
#         return Response({'message': 'Deleted successfully.'}, status=status.HTTP_204_NO_CONTENT)


# class FetchAllCustomerListAPIView(APIView):
#     def post(self, request):
#         adminId = request.data.get('userId')
#         page_size = int(request.data.get('page_size', 10))  # Default page_size is 10
#         page = int(request.data.get('page', 1))

#         if not adminId:
#             return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             admin = MainUser.objects.get(id=adminId)
#         except MainUser.DoesNotExist:
#             return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)
#         customers = Customer.objects.filter(admin=admin).order_by('-createdAt')
#         serializer = CustomerSerializer(customers, many=True, context={'admin': admin})

#         if page_size == -1:
#             return Response({
#                 'owners': serializer.data,
#                 'total_count': customers.count(),
#                 'page': 1,
#                 'page_size': 1

#             }, status=status.HTTP_200_OK)

#         paginator = Paginator(customers, page_size)
#         total_count = paginator.count
#         try:
#             paginated_customers = paginator.page(page)
#         except PageNotAnInteger:
#             paginated_customers = paginator.page(1)
#         except EmptyPage:
#             paginated_customers = paginator.page(paginator.num_pages)

#         paginated_customers_serializer = CustomerSerializer(paginated_customers, many=True,
#                                                             context={'admin': admin})
#         paginated_customers_data = paginated_customers_serializer.data
#         return Response(
#             {
#                 'owners': paginated_customers_data,
#                 'total_count': total_count,
#                 'page': page,
#                 'page_size': paginator.num_pages}, status=status.HTTP_200_OK)


# class FetchCustomerByIdAPIView(APIView):
#     permission_classes = [AllowAny]  # Adjust permissions as needed

#     def post(self, request):
#         # Expect 'id' to be provided in the request data for POST requests
#         customer_id = request.data.get('id')
#         adminId = request.data.get('userId')

#         if not adminId:
#             return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             admin = MainUser.objects.get(id=adminId)
#         except MainUser.DoesNotExist:
#             return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

#         if customer_id is None:
#             return Response({'error': 'ID not provided.'}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             customer = Customer.objects.get(pk=customer_id, admin=admin)
#         except Customer.DoesNotExist:
#             return Response({'error': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

#         serializer = CustomerSerializer(customer, context={'admin': admin})
#         return Response(serializer.data, status=status.HTTP_200_OK)


# class SwitchStatusesAPIView(APIView):
#     def post(self, request):
#         id = request.data.get('id')
#         customerStatus = request.data.get('status')
#         adminId = request.data.get('userId')

#         if not adminId:
#             return Response({'error': 'User ID is required in query parameters.'}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             admin = MainUser.objects.get(id=adminId)
#         except MainUser.DoesNotExist:
#             return Response({'error': 'User ID not found in MainUser table.'}, status=status.HTTP_404_NOT_FOUND)

#         try:
#             customer = Customer.objects.get(pk=id, admin=admin)
#         except Customer.DoesNotExist:
#             return Response({'error': 'Customer not found.'}, status=status.HTTP_404_NOT_FOUND)

#         serializer = CustomerSerializer(customer, data=request.data, partial=True, context={'admin': admin})
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_200_OK)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

