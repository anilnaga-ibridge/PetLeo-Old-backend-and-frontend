from django.conf import settings
from django.shortcuts import redirect
from django.urls import reverse


class ServicePermissionMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            allowed_services = request.user.services.values_list('permission_codename', flat=True)
            service_required = request.resolver_match.url_name
            if service_required not in allowed_services:
                return redirect(reverse('no_permission'))

        response = self.get_response(request)
        return response
