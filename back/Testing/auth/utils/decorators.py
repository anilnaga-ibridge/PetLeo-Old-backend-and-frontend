from functools import wraps

def allow_superadmin_unauthenticated(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        request.allow_superadmin_unauthenticated = True
        return view_func(request, *args, **kwargs)
    return _wrapped_view
