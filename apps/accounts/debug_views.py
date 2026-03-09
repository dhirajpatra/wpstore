from django.http import HttpResponse
from .views import register_view as original_register, profile_view as original_profile
import traceback

def debug_register_view(request):
    try:
        return original_register(request)
    except Exception as e:
        return HttpResponse(f"Register Error: {str(e)}<br><pre>{traceback.format_exc()}</pre>", status=500)

def debug_profile_view(request):
    try:
        return original_profile(request)
    except Exception as e:
        from django.conf import settings
        import os
        debug_info = f"""
        Profile Error: {str(e)}
        DEBUG: {settings.DEBUG}
        ALLOWED_HOSTS: {settings.ALLOWED_HOSTS}
        SECURE_SSL_REDIRECT: {getattr(settings, 'SECURE_SSL_REDIRECT', 'Not set')}
        HTTP_X_FORWARDED_PROTO: {request.META.get('HTTP_X_FORWARDED_PROTO')}
        
        Traceback:
        {traceback.format_exc()}
        """
        return HttpResponse(f"<pre>{debug_info}</pre>", status=500)
