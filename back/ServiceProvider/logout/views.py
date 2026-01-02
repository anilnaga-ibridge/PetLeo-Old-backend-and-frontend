from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.exceptions import TokenError

from SuperAdmin.models import SuperAdmin
from ServiceProvider.models import MainUser
from Boarding.models import Boarder
from Daycare.models import DaycareTaker
from Grooming.models import Groomer
from PetSitterList.models import PetSitter
from PetStoreList.models import PetStore
from Training.models import Trainer
from Veterinary.models import Veterinarian
from Walking.models import Walker
from ServiceProvider.auth_utils.generateAndVerifyToken import TokenGenerator
from django.core.cache import cache
from SuperAdmin.permissions import IsAuthenticatedOrSuperAdmin, IsSuperAdmin, IsSuperAdminOrActiveMainUser, IsSuperAdminOrVerifiedMainUser



EMPLOYEE_MODELS = [
    SuperAdmin,
    MainUser,
    Boarder,
    DaycareTaker,
    Groomer,
    PetSitter,
    PetStore,
    Trainer,
    Veterinarian,
    Walker
]


class LogoutView(APIView):
    permission_classes=[AllowAny]

    def post(self, request, format=None):
        refresh_token = request.data.get('refresh_token')
        if not refresh_token:
            return Response({'error': 'Refresh token is required.'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({'message': 'Logout successful.'}, status=status.HTTP_200_OK)
        except TokenError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        


# class UserLogoutAPI(APIView):
#     permission_classes=[]
#     authentication_classes = []
#     def post(self, request):
#         user_id = request.data.get('userId', None)
#         user_type = request.data.get('user_type')

#         if not user_id or not user_type:
#             return Response({'error': 'Missing userId or user_type.'},
#                             status=status.HTTP_400_BAD_REQUEST)

#         user = None

#         try:
#             if user_type == 'superAdmin':
#                 user = SuperAdmin.objects.get(pk=user_id)

#             elif user_type in ['company', 'individual']:
#                 user = MainUser.objects.get(pk=user_id)

#             elif user_type == 'subuser':
#                 for model in EMPLOYEE_MODELS:
#                     try:
#                         user = model.objects.get(pk=user_id)
#                         break
#                     except model.DoesNotExist:
#                         continue
#                 if user is None:
#                     return Response({'error': 'Service provider not found.'},
#                                     status=status.HTTP_400_BAD_REQUEST)
#             else:
#                 return Response({'error': 'Invalid user_type.'},
#                                 status=status.HTTP_400_BAD_REQUEST)

#         except (SuperAdmin.DoesNotExist, MainUser.DoesNotExist, Exception) as e:
#             return Response({'error': f'User not found or invalid ID: {str(e)}'},
#                             status=status.HTTP_400_BAD_REQUEST)
#         print("Logging out:", user_type, user_id)
#         print("Before:", user.is_active, user.activity_status)
#         user.activity_status = 'in_active'
#         user.is_active = False
#         user.save()
#         print("After:", user.is_active, user.activity_status)
        
#         # ✅ Remove token hash from cache
#         auth_header = request.headers.get('Authorization')
#         print('[auth_header]:', auth_header)
#         if auth_header and auth_header.startswith("Bearer "):
#             token = auth_header.split(" ")[1]
#             print('[TOKEN]', token)
#             token_hash = TokenGenerator().get_token_hash(token)
#             cache.delete(token_hash)

#         return Response({'message': 'Logout successful.'},
#                         status=status.HTTP_200_OK)
        
        
class UserLogoutAPI(APIView):
    permission_classes = []
    authentication_classes = []

    def post(self, request):
        user_id = request.data.get('userId')
        user_type = request.data.get('user_type', '')

        if not user_id or not user_type:
            return Response({'error': 'Missing userId or user_type.'},
                            status=status.HTTP_400_BAD_REQUEST)

        user = None

        try:
            if user_type == 'superAdmin':
                user = SuperAdmin.objects.get(pk=user_id)
            elif user_type in ['company', 'individual']:
                user = MainUser.objects.get(pk=user_id)
            elif user_type == 'subuser':
                for model in EMPLOYEE_MODELS:
                    try:
                        user = model.objects.get(pk=user_id)
                        break
                    except model.DoesNotExist:
                        continue
                if user is None:
                    return Response({'error': 'Subuser not found.'},
                                    status=status.HTTP_400_BAD_REQUEST)
            else:
                return Response({'error': 'Invalid user_type.'},
                                status=status.HTTP_400_BAD_REQUEST)
        except (SuperAdmin.DoesNotExist, MainUser.DoesNotExist) as e:
            return Response({'error': f'User not found: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'error': f'Unexpected error: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        print("Logging out:", user.__class__.__name__, user_id)
        if hasattr(user, 'activity_status'):
            user.activity_status = 'in_active'
        if hasattr(user, 'is_active'):
            user.is_active = False
        user.save()

        auth_header = request.headers.get('Authorization')
        print('[auth_header]:', auth_header)
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]
            print('[SuperAdmin Logout] Token:', token)
            token_hash = TokenGenerator().get_token_hash(token)
            print('[SuperAdmin Logout] Token Hash:', token_hash)
            cache.delete(token_hash)

        return Response({'message': 'Logout successful.'},
                        status=status.HTTP_200_OK)


        
# class UserLogoutAPI(APIView):
#     def post(self, request):
#         print('req.data', request.data)
#         userId = request.query_params.get('userId')
#         user_role = request.data.get('user_type')
        
#         user = None  # Ensure variable is defined
        
#         user_roles = ['company', 'individual', 'boarder', 'dayCaretaker', 'groomer',
#                 'petitter', 'petStore', 'trainer', 'veterinarian', 'walker']
         
#         try:
#             if user_role == 'superAdmin':
#                 print('user_role1', user_role)
#                 user = SuperAdmin.objects.get(pk=userId)
#             elif user_role in user_roles:
#                 print('user_role2', user_role)
#                 user = MainUser.objects.get(pk=userId)
#             else:
#                 return Response({'error': 'Invalid user role.'}, status=status.HTTP_400_BAD_REQUEST)

#         except (MainUser.DoesNotExist, SuperAdmin.DoesNotExist):
#             return Response({'error': 'User not found.'}, status=status.HTTP_400_BAD_REQUEST)
        
#         user.activity_status = 'in_active'
#         user.is_active = False
#         user.save()
        
#         return Response({'message': 'Logout Successfull.'}, status=status.HTTP_200_OK)