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
        return HttpResponse(f"Profile Error: {str(e)}<br><pre>{traceback.format_exc()}</pre>", status=500)
