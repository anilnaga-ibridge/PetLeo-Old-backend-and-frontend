"""
URL configuration for conf project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

urlpatterns = [
    # path('admin/', admin.site.urls),
    # path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    # path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/v1/', include('djoser.urls')),
    path('api/v1/', include('djoser.urls.authtoken')),
    # path('api/auth/MainApp/', include('MainApp.urls')),
    path('api/auth/ServiceProvider/', include('ServiceProvider.urls')),
    path('api/auth/Customer/', include('Customers.urls')),
    path('api/auth/SuperAdmin/', include('SuperAdmin.urls')),
    path('api/auth/SuperAdmin/StaticServices/', include('StaticServices.urls')),
    path('api/auth/CategoriesForServices/', include('CreateCategoriesForAllServices.urls')),
    path('api/auth/Service/', include('Boarding.urls')),
    path('api/auth/Service/', include('Daycare.urls')),
    path('api/auth/Service/', include('Grooming.urls')),
    path('api/auth/Service/', include('PetSitterList.urls')),
    path('api/auth/Service/', include('PetStoreList.urls')),
    path('api/auth/Service/', include('Veterinary.urls')),
    path('api/auth/Service/', include('Training.urls')),
    path('api/auth/Service/', include('Walking.urls')),
    path('api/auth/Settings/', include('Settings.urls')),
    path('api/auth/Users/', include('Users.urls')),
    # path('api/auth/RolesAndPermissions/', include('RolesAndPermissions.urls')),
    path('api/', include('logs.urls')),
    path('api/auth/SuperAdmin/Plans/', include('Plans.urls')),
    path('api/auth/Subscription/', include('Subscription.urls')),
    path('api/auth/notification/', include('Notifications.urls')),
    path('api/auth/support/ticket/', include('SupportAndTicket.urls')),
    path('api/auth/dynamic/services/', include('Services.urls')),
    path('api/auth/dynamic-pet/', include('DynamicPets.urls')),
    path('api/auth/accounts/', include('Accounts.urls')),
    path('api/auth/prescription/', include('Prescription.urls')),
]
