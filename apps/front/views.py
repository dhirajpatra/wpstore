from django.shortcuts import render
from django.urls import reverse


def index_view(request):
    """Landing page. Redirect authenticated users to order/dashboard."""
    if request.user.is_authenticated:
        # send them to dashboard page (per requirement)
        from django.shortcuts import redirect

        return redirect("orders:dashboard")

    # not logged in, show marketing landing
    context = {}
    # we could still calculate next_step_text for guests but not needed now
    return render(request, "front/index.html", context)
