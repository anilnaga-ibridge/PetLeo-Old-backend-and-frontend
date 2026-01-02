from django.utils.deprecation import MiddlewareMixin

class SuperAdminSecurityMiddleware(MiddlewareMixin):
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if (request.user.is_authenticated and 
            hasattr(request.user, 'is_super_admin') and 
            request.user.is_super_admin):
            request.session.set_expiry(3600)  # 1 hour session for superadmins
            response = self.get_response(request)
            response['X-SuperAdmin-Access'] = 'true'
            # Add security headers
            response['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
            response['X-Content-Type-Options'] = 'nosniff'
            return response
        return self.get_response(request)