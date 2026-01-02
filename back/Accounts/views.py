from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.hashers import check_password
from .utils import EMPLOYEE_MODELS


class EmployeeLoginView(APIView):
    allow_superadmin_unauthenticated = True
    def post(self, request):
        email = request.data.get("email")
        password = request.data.get("password")

        if not email or not password:
            return Response({"error": "Email and password are required"}, status=status.HTTP_400_BAD_REQUEST)

        for role_name, model in EMPLOYEE_MODELS:
            try:
                user = model.objects.get(email=email)

                if user.blocked:
                    return Response({"error": "User is blocked"}, status=status.HTTP_403_FORBIDDEN)

                if not check_password(password, user.password):
                    return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)
                
                response_data = {
                    "role": role_name,
                    "user_id": str(user.id),
                    "fullName": user.fullName,
                    "email": user.email,
                    "avatar": user.avatar.url if user.avatar else None,
                    "verificationStatus": user.verificationStatus,
                }

                return Response({
                    "message": "Login successful",
                    "role": role_name,
                    "user_id": str(user.id),
                    "fullName": user.fullName,
                    "email": user.email,
                    "avatar": user.avatar.url if user.avatar else None,
                    "verificationStatus": user.verificationStatus,
                    'userData': response_data,
                    'userAbilities': [{"action": "manage", "subject": "all"}]
                })

            except model.DoesNotExist:
                continue

        return Response({"error": "Invalid email or password"}, status=401)


class EmployeeSignup(APIView):
    allow_superadmin_unauthenticated = True
    def post(self, request):
        role = request.data.get("role")
        model = dict(EMPLOYEE_MODELS).get(role)

        if not model:
            return Response({"error": "Invalid role"}, status=400)

        email = request.data.get("email")
        if model.objects.filter(email=email).exists():
            return Response({"error": "Email already exists"}, status=400)

        user = model(
            email=email,
            fullName=request.data.get("fullName"),
            # ...other fields
        )
        user.set_password(request.data.get("password"))
        user.save()
        
        response_data = {
            "role": role,
            "user_id": str(user.id),
            "fullName": user.fullName,
            "email": user.email,
            "avatar": user.avatar.url if user.avatar else None,
            "verificationStatus": user.verificationStatus,
        }

        return Response({
            "message": f"{role.capitalize()} created successfully",
            'userData': response_data,
            'userAbilities': [{"action": "manage", "subject": "all"}]
            }, status=201)
