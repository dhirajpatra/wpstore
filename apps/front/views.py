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
    return render(request, "front/index.html", context)


def about_view(request):
    return render(request, "front/about.html")


def privacy_policy_view(request):
    return render(request, "front/privacy-policy.html")


def terms_view(request):
    return render(request, "front/terms.html")


def refund_policy_view(request):
    return render(request, "front/refund-policy.html")


def contact_view(request):
    return render(request, "front/contact.html")
