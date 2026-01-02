from django.urls import path
from .views import EmployeeLoginView, EmployeeSignup

urlpatterns = [
    path("employee/login/", EmployeeLoginView.as_view(), name="employee-login"),
    path("employee/register/", EmployeeSignup.as_view(), name="employee-login"),
]
