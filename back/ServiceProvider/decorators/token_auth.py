# 1st priority (no auth for sub-user)
# from django.http import JsonResponse
# from ServiceProvider.auth_utils.token_utils import TokenGenerator
# from SuperAdmin.models import SuperAdmin
# from ServiceProvider.models import MainUser
# class TokenAuthMiddleware:
#     def __init__(self, get_response):
#         self.get_response = get_response
#         self.token_generator = TokenGenerator()

#     def __call__(self, request):
#         # ✅ Skip auth for public endpoints
#         if request.path in [
#             '/api/auth/ServiceProvider/login/',
#             '/api/auth/ServiceProvider/verifyOTP/',
#             '/api/auth/ServiceProvider/register/',
#             '/api/auth/SuperAdmin/login/',
#         ]:
#             return self.get_response(request)

#         auth_header = request.headers.get('Authorization')
#         if not auth_header or not auth_header.startswith("Bearer "):
#             return JsonResponse({'error': 'Authorization header missing'}, status=401)

#         try:
#             token = auth_header.split(' ')[1]
            
#             payload = self.token_generator.verify_token(token)
#             print("Decoded Payload:", payload)
#             if not payload:
#                 return JsonResponse({'error': 'Invalid or expired token'}, status=401)

#             user_data = payload.get('user_data', {})
#             user_role = user_data.get('role')
#             user_id = payload.get('sub')

#             # Inject into request
#             request.user_data = user_data
#             request.user_id = user_id
#             request.user_role = user_role
#             request.is_superadmin = (user_role == 'superAdmin')

#             # ✅ Optional: attach Django user object
#             if request.is_superadmin:
#                 request.user = SuperAdmin.objects.get(id=user_id)
#             else:
#                 request.user = MainUser.objects.get(id=user_id)

#         except MainUser.DoesNotExist:
#             return JsonResponse({'error': 'MainUser not found'}, status=401)
#         except SuperAdmin.DoesNotExist:
#             return JsonResponse({'error': 'SuperAdmin not found'}, status=401)
#         except Exception as e:
#             return JsonResponse({'error': 'Invalid authorization header'}, status=401)

#         return self.get_response(request)

# Working fine for all user types authentication
from django.http import JsonResponse
from ServiceProvider.auth_utils.generateAndVerifyToken import TokenGenerator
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

EMPLOYEE_MODELS = [
    Boarder,
    DaycareTaker,
    Groomer,
    PetSitter,
    PetStore,
    Trainer,
    Veterinarian,
    Walker
]

ROLE_MODEL_MAP = {
    # 'mainUser': MainUser,
    'boarder': Boarder,
    'daycare': DaycareTaker,
    'groomer': Groomer,
    'petsitter': PetSitter,
    'petstore': PetStore,
    'trainer': Trainer,
    'veterinarian': Veterinarian,
    'walker': Walker,
}

class TokenAuthMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.token_generator = TokenGenerator()

    def __call__(self, request):
        if request.path in [
            '/api/auth/ServiceProvider/login/',
            '/api/auth/ServiceProvider/verifyOTP/',
            '/api/auth/ServiceProvider/resendOTP/',
            '/api/auth/ServiceProvider/register/',
            '/api/auth/SuperAdmin/login/',
        ]:
            return self.get_response(request)

        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith("Bearer "):
            return JsonResponse({'error': 'Authorization header missing'}, status=401)

        try:
            token = auth_header.split(' ')[1]
            payload = self.token_generator.verify_token(token)

            print("[DEBUG] Decoded Payload:", payload)

            if not isinstance(payload, dict):
                return JsonResponse({'error': 'Invalid token format'}, status=401)

            user_data = payload.get('user_data', {})
            user_id = payload.get('sub')
            user_role = user_data.get('role')

            request.user_data = user_data
            request.user_id = user_id
            request.user_role = user_role
            request.is_superadmin = (user_role == 'superAdmin')

            if request.is_superadmin:
                request.user = SuperAdmin.objects.get(id=user_id)
            elif user_role == 'company' or user_role == 'individual':
                request.user = MainUser.objects.get(id=user_id)
            elif user_role in ROLE_MODEL_MAP:
                model = ROLE_MODEL_MAP[user_role]
                request.user = model.objects.get(id=user_id)
            elif user_role == 'subuser':
                # Try all employee models to locate the subuser
                for model in EMPLOYEE_MODELS:
                    try:
                        request.user = model.objects.get(id=user_id)
                        break
                    except model.DoesNotExist:
                        continue
                else:
                    return JsonResponse({'error': 'Subuser not found'}, status=401)
            else:
                return JsonResponse({'error': f'Unrecognized role: {user_role}'}, status=401)

        except (MainUser.DoesNotExist, SuperAdmin.DoesNotExist):
            return JsonResponse({'error': 'User not found'}, status=401)
        except Exception as e:
            print("Middleware Exception:", str(e))
            return JsonResponse({'error': 'Token validation error'}, status=401)

        return self.get_response(request)


# 2 with super admin skipping auth  but have errors
# class TokenAuthMiddleware(MiddlewareMixin):
#     def __init__(self, get_response):
#         self.get_response = get_response
#         self.token_generator = TokenGenerator()
#         super().__init__(get_response)

#     def process_view(self, request, view_func, view_args, view_kwargs):
#         open_paths = [
#             '/api/auth/ServiceProvider/login/',
#             '/api/auth/ServiceProvider/verifyOTP/',
#             '/api/auth/ServiceProvider/register/',
#             '/api/auth/SuperAdmin/login/',
#         ]

#         print(f"\n[Middleware] Processing path: {request.path}")

#         if request.path in open_paths:
#             print("[Middleware] Skipping token auth (open path)")
#             return None

#         # Detect class-based or function-based view
#         view_cls = getattr(view_func, 'view_class', None)
#         if view_cls:
#             print(f"[Middleware] View class: {view_cls.__name__}")
#             if getattr(view_cls, 'allow_superadmin_unauthenticated', False):
#                 print("[Middleware] ✅ SuperAdmin allowed unauthenticated access")
#                 return None
#         elif getattr(view_func, 'allow_superadmin_unauthenticated', False):
#             print("[Middleware] ✅ SuperAdmin allowed unauthenticated access (function view)")
#             return None

#         # Normalize invalid headers
#         auth_header = request.headers.get('Authorization', '').strip()
#         if auth_header in ['', 'Bearer', 'Bearer undefined', 'Bearer null']:
#             print("[Middleware] ❌ Invalid Authorization header")
#             return JsonResponse({'error': 'Authorization header missing'}, status=401)

#         try:
#             token = auth_header.split(' ')[1]
#             payload = self.token_generator.verify_token(token)

#             if not payload:
#                 print("[Middleware] ❌ Invalid or expired token")
#                 return JsonResponse({'error': 'Invalid or expired token'}, status=401)

#             request.user_data = payload.get('user_data', {})
#             request.user_id = payload.get('sub')
#             print(f"[Middleware] ✅ Token verified for user_id: {request.user_id}")

#         except Exception as e:
#             print(f"[Middleware] ❌ Token parse error: {e}")
#             return JsonResponse({'error': 'Invalid authorization header'}, status=401)

#         return None
