from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework import status
from rest_framework_simplejwt.tokens import UntypedToken
from django.contrib.auth import get_user_model

# Assuming you have a model to check the plan for a user
from Plans.models import Plans  # Modify this according to your plan model
from ServiceProvider.newLogin.serializers import RegisterSerializer
from SuperAdmin.models import SuperAdmin
from SuperAdmin.serializers import SuperAdminLoginSerializer
from ServiceProvider.models import MainUser
from ServiceProvider.utils import get_plan_and_permissions, get_plans_and_permissions



class VerifyTokenAPIView(APIView):
    # permission_classes = [AllowAny]

    def get_user_by_token(self, token):
        try:
            # Decode token and validate user
            UntypedToken(token)  # This will decode the token and ensure it's valid
            
            # Check for SuperAdmin and MainUser
            user = None
            try:
                user = SuperAdmin.objects.get(token=token)
            except SuperAdmin.DoesNotExist:
                try:
                    user = MainUser.objects.get(token=token)
                except MainUser.DoesNotExist:
                    pass

            return user
        except Exception:
            return None

    def get_user_plan_permissions(self, user):
        # Check the user's plan and related permissions
        if user.currentPlan:
            # Assuming you have a method that returns plan details and permissions
            plan_permissions = get_plans_and_permissions(user.currentPlan)
            return plan_permissions
        return {}

    def get(self, request, format=None):
        token = request.headers.get('Authorization')  # Get token from header
        if not token:
            return Response({"error": "Token is missing."}, status=status.HTTP_400_BAD_REQUEST)
        
        # Remove 'Bearer' prefix if present
        if token.startswith("Bearer "):
            token = token[7:]

        # Get user by token (check if user is SuperAdmin or MainUser)
        user = self.get_user_by_token(token)
        if not user:
            return Response({"error": "Invalid or expired token."}, status=status.HTTP_401_UNAUTHORIZED)

        # Get user role and plan permissions
        user_data = None
        if isinstance(user, SuperAdmin):
            user_data = SuperAdminLoginSerializer(user).data  # Serialize SuperAdmin data
        elif isinstance(user, MainUser):
            user_data = RegisterSerializer(user).data  # Serialize MainUser data
        
        user_plan_permissions = self.get_user_plan_permissions(user)

        response_data = {
            'userData': user_data,
            'token': token,
            'user_role': user.user_role,
            'plan_data': user_plan_permissions,
        }

        # Customize response based on the user role
        if isinstance(user, SuperAdmin):
            response_data['super_admin_data'] = self.get_services_with_static_permissions()
        elif isinstance(user, MainUser):
            response_data['service_provider_data'] = self.get_service_provider_data(user)

        return Response(response_data, status=status.HTTP_200_OK)

    def get_services_with_static_permissions(self):
        # Your existing logic to fetch services and permissions
        pass

    def get_service_provider_data(self, user):
        # Logic for fetching Service Provider data, similar to your other views
        pass
