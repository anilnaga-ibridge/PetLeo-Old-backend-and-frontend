# views.py

import os
import uuid
import hashlib
from django.core.files.storage import default_storage
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated

from conf import settings
from .serializers import DocumentVerificationSerializer
from ServiceProvider.models import MainUser
from ServiceProvider.auth_utils.utils import get_user_from_token
from rest_framework.exceptions import AuthenticationFailed

class DocumentVerificationAPIView(APIView):
    permission_classes=[AllowAny]
    
    def post(self, request, format=None):
        # id = request.query_params.get('id')
        try:
            auth_data = get_user_from_token(request)
            user = auth_data['user']
            role = auth_data['user_role']
            user_id = auth_data['user_id']
            token_data = auth_data['token_data']
        except AuthenticationFailed as e:
            return Response({'error': str(e)}, status=401)

        try:
            user = MainUser.objects.get(id=uuid.UUID(user_id))
        except MainUser.DoesNotExist:
            return Response({'error': 'ServiceProvider not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = DocumentVerificationSerializer(data=request.data)

        if serializer.is_valid():
            if not user.is_allFields_verified:

                def save_file_details(user, file_field, file):
                    user_folder = os.path.join(settings.MEDIA_ROOT, f'user_{user.id}')
                    os.makedirs(user_folder, exist_ok=True)

                    # Shorten the file name using a hash
                    file_name_hash = hashlib.md5(file.name.encode()).hexdigest()[:10]
                    file_extension = os.path.splitext(file.name)[1]
                    file_name = f"{file_field}_{file_name_hash}{file_extension}"

                    file_path = os.path.join(user_folder, file_name)
                    saved_path = default_storage.save(file_path, file)
                    file_url = default_storage.url(saved_path)

                    file_size_mb = round(file.size / (1024 * 1024), 2)

                    file_details = {
                        "name": file.name,
                        "size": f"{file_size_mb} MB",
                        "path": file_url,
                    }

                    return file_details, saved_path

                def validate_file(file, file_field):
                    file_type = file.content_type
                    file_size_mb = file.size / (1024 * 1024)  # MB

                    allowed_types = {
                        'image/jpeg': 4,
                        'image/png': 4,
                        'application/pdf': 2,
                    }

                    max_size = allowed_types.get(file_type)
                    if max_size and file_size_mb <= max_size:
                        return True, None

                    allowed_extensions = ['JPG (max 4MB)', 'PNG (max 4MB)', 'PDF (max 2MB)']
                    error_message = (
                        f"{file_field} must be one of the following types: {', '.join(allowed_extensions)}. "
                        f"You uploaded a file with type '{file_type}' and size {round(file_size_mb, 2)}MB."
                    )
                    return False, error_message

                validated_data = serializer.validated_data
                user.aadharCardNumber = validated_data.get('aadharCardNumber')

                # Validate and save business registration proof
                business_registration_proof = validated_data.get('business_registration_proof')
                is_valid, error_message = validate_file(business_registration_proof, 'business_registration_proof')
                if not is_valid:
                    return Response({'error': error_message}, status=status.HTTP_400_BAD_REQUEST)
                business_registration_proof_details, business_registration_proof_path = save_file_details(
                    user, 'business_registration_proof', business_registration_proof
                )
                user.business_registration_proof = business_registration_proof_path
                user.business_registration_proof_size = str(business_registration_proof_details['size'])

                # Validate and save company PAN file
                company_pan_file = validated_data.get('company_pan_file')
                is_valid, error_message = validate_file(company_pan_file, 'company_pan_file')
                if not is_valid:
                    return Response({'error': error_message}, status=status.HTTP_400_BAD_REQUEST)
                company_pan_file_details, company_pan_file_path = save_file_details(
                    user, 'company_pan_file', company_pan_file
                )
                user.company_pan_file = company_pan_file_path
                user.company_pan_file_size = str(company_pan_file_details['size'])

                # Mark verification fields
                user.is_documents_verified = True
                user.current_step = 3
                if (user.is_email_verified and user.is_businessOverview_verified and
                        user.is_businessDetails_verified and user.is_documents_verified):
                    user.is_allFields_verified = True
                user.save()

                response_data = {
                    'message': 'Documents verified and uploaded successfully',
                    'userData': {
                        'id': user.id,
                        'email': user.email,
                        'contact': user.contact,
                        'fullName': user.fullName,
                        # 'role': user.role,
                        'user_role': user.user_role,
                        'is_verified': user.is_verified,
                        'is_email_verified': user.is_email_verified,
                        'is_businessOverview_verified': user.is_businessOverview_verified,
                        'is_businessDetails_verified': user.is_businessDetails_verified,
                        'is_documents_verified': user.is_documents_verified,
                        'business_type': user.business_type,
                        'business_category': user.business_category,
                        'business_description': user.business_description,
                        'business_pan': user.business_pan,
                        'business_name': user.business_name,
                        'authorised_signatory_pan': user.authorised_signatory_pan,
                        'pan_owner_name': user.pan_owner_name,
                        'billing_label': user.billing_label,
                        'address': user.address,
                        'pincode': user.pincode,
                        'landmark': user.landmark,
                        'city': user.city,
                        'state': user.state,
                        'operational_address': user.operational_address,
                        'gstIn': user.gstIn,
                        'other_address': user.other_address,
                        'aadharCardNumber': user.aadharCardNumber,
                        'documents': [
                            {
                                'type': 'business_registration_proof',
                                'path': business_registration_proof_details["path"],
                                'size': user.business_registration_proof_size,
                            },
                            {
                                'type': 'company_pan_file',
                                'path': company_pan_file_details["path"],
                                'size': user.company_pan_file_size,
                            },
                        ],
                        'is_allFields_verified': user.is_allFields_verified,
                        'current_step': user.current_step,
                        'currentPlan': user.currentPlan,
                        'activity_status': user.activity_status,
                        "plan": list(user.plan.values("id", "title")),
                    }
                }
                return Response(response_data, status=status.HTTP_200_OK)

            return Response({'error': 'Documents data already exists.'}, status=status.HTTP_400_BAD_REQUEST)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# class DocumentVerificationAPIView(APIView):
#     def post(self, request, format=None):
#         print('req.data', request.data)
#         id = request.query_params.get('id')

#         try:
#             user = MainUser.objects.get(id=uuid.UUID(id))
#         except MainUser.DoesNotExist:
#             return Response({'error': 'ServiceProvider not found'}, status=status.HTTP_404_NOT_FOUND)

#         serializer = DocumentVerificationSerializer(data=request.data)
#         print('serializer', serializer)
#         print('serializer.is_valid', serializer.is_valid())
#         print('serializer.err', serializer.errors)
#         if serializer.is_valid():
#             if not user.is_allFields_verified:
#                 def save_file_details(user, file_field, file):
                    
#                     user_folder = os.path.join(settings.MEDIA_ROOT, f'user_{user.id}')
#                     os.makedirs(user_folder, exist_ok=True)

#                     # Shorten the file name using a hash
#                     file_name_hash = hashlib.md5(file.name.encode()).hexdigest()[:10]
#                     file_extension = os.path.splitext(file.name)[1]
#                     file_name = f"{file_field}_{file_name_hash}{file_extension}"
                    

#                     file_path = os.path.join(user_folder, file_name)
#                     saved_path = default_storage.save(file_path, file)
#                     file_url = default_storage.url(saved_path)

#                     file_size_mb = round(file.size / (1024 * 1024), 2)

#                     file_details = {
#                         "name": file.name,
#                         "size": f"{file_size_mb} MB",
#                         "path": file_url,
#                     }

#                     return file_details, saved_path

#                 def validate_file(file, file_field):
#                     # Validate file type and size
#                     file_type = file.content_type
#                     file_size_mb = file.size / (1024 * 1024)  # File size in MB

#                     if file_type in ['image/jpeg', 'image/png'] and file_size_mb <= 4:
#                         return True, None
#                     elif file_type == 'application/pdf' and file_size_mb <= 2:
#                         return True, None
#                     else:
#                         return False, f"{file_field} should be JPG/PNG of size up to 4MB or PDF of size up to 2MB"

#                 validated_data = serializer.validated_data
#                 user.aadharCardNumber = validated_data.get('aadharCardNumber')

#                 # Validate and save business registration proof
#                 business_registration_proof = validated_data.get('business_registration_proof')
#                 is_valid, error_message = validate_file(business_registration_proof, 'business_registration_proof')
#                 if not is_valid:
#                     return Response({'error': error_message}, status=status.HTTP_400_BAD_REQUEST)
#                 business_registration_proof_details, business_registration_proof_path = save_file_details(
#                     user,
#                     'business_registration_proof',
#                     business_registration_proof
#                 )
#                 user.business_registration_proof = business_registration_proof_path
#                 user.business_registration_proof_size = str(business_registration_proof_details['size'])
#                 # Validate and save company PAN file
#                 company_pan_file = validated_data.get('company_pan_file')
#                 is_valid, error_message = validate_file(company_pan_file, 'company_pan_file')
#                 if not is_valid:
#                     return Response({'error': error_message}, status=status.HTTP_400_BAD_REQUEST)
#                 company_pan_file_details, company_pan_file_path = save_file_details(
#                     user,
#                     'company_pan_file',
#                     company_pan_file
#                 )
#                 user.company_pan_file = company_pan_file_path
#                 user.company_pan_file_size = str(company_pan_file_details['size'])
#                 user.is_documents_verified = True
#                 user.current_step = 3
#                 if (user.is_email_verified and user.is_businessOverview_verified and
#                         user.is_businessDetails_verified and user.is_documents_verified):
#                     user.is_allFields_verified = True
#                 user.save()
#                 response_data = {
#                     'message': 'Documents verified and uploaded successfully',
#                     'userData': {
#                         'id': user.id,
#                         'email': user.email,
#                         'contact': user.contact,
#                         'fullName': user.fullName,
#                         'role': user.role,
#                         'user_role': user.user_role,
#                         'is_verified': user.is_verified,
#                         'is_email_verified': user.is_email_verified,
#                         'is_businessOverview_verified': user.is_businessOverview_verified,
#                         'is_businessDetails_verified': user.is_businessDetails_verified,
#                         'is_documents_verified': user.is_documents_verified,
#                         'business_type': user.business_type,
#                         'business_category': user.business_category,
#                         'business_description': user.business_description,
#                         'business_pan': user.business_pan,
#                         'business_name': user.business_name,
#                         'authorised_signatory_pan': user.authorised_signatory_pan,
#                         'pan_owner_name': user.pan_owner_name,
#                         'billing_label': user.billing_label,
#                         'address': user.address,
#                         'pincode': user.pincode,
#                         'landmark': user.landmark,
#                         'city': user.city,
#                         'state': user.state,
#                         'operational_address': user.operational_address,
#                         'gstIn': user.gstIn,
#                         'other_address': user.other_address,
#                         'aadharCardNumber': user.aadharCardNumber,
#                         'documents': [
#                                 {
#                                     'type': 'business_registration_proof',
#                                     'path': business_registration_proof_details["path"],
#                                     'size': user.business_registration_proof_size,
#                                 },
#                                 {
#                                     'type': 'company_pan_file',
#                                     'path': company_pan_file_details["path"],
#                                     'size': user.company_pan_file_size,
#                                 },
#                             ],
#                         'is_allFields_verified': user.is_allFields_verified,
#                         'current_step': user.current_step,
#                         'currentPlan': user.currentPlan,
#                         'status': user.status,
#                         "plan": list(user.plan.values("id", "title")), 
#                     }
#                 }
#                 return Response(response_data, status=status.HTTP_200_OK)
#             return Response({'message': 'Documents data already exists.'}, status=status.HTTP_400_BAD_REQUEST)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
