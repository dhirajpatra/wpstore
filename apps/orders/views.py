from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from apps.catalog.models import Category, Template
from .models import Order, OrderDelivery
from .forms import NewOrderForm
import os
try:
    from hostinger_api.models.domains_v1_availability_availability_request import (
        DomainsV1AvailabilityAvailabilityRequest,
    )
    from hostinger_api import ApiClient, Configuration
    from hostinger_api.api import DomainsAvailabilityApi

    HOSTINGER_AVAILABLE = True
except ImportError:
    HOSTINGER_AVAILABLE = False


@login_required
def dashboard_view(request):
    orders = request.user.orders.all()
    subscription = request.user.active_subscription
    
    from .gemini_service import GeminiChatService
    service = GeminiChatService(request.user)
    remaining_tokens = service.get_remaining_tokens()
    
    return render(
        request,
        "orders/dashboard.html",
        {
            "orders": orders,
            "subscription": subscription,
            "remaining_tokens": remaining_tokens,
        },
    )


@login_required
def new_order_step1_view(request):
    """Step 1: Select category."""
    # Must have active subscription
    subscription = request.user.active_subscription
    if not subscription or not subscription.is_valid:
        messages.warning(request, "Please subscribe to a plan before placing an order.")
        return redirect("subscriptions:plans")

    categories = Category.objects.filter(is_active=True)
    return render(request, "orders/step1_category.html", {"categories": categories})


@login_required
def new_order_step2_view(request, category_slug):
    """Step 2: Select template within chosen category."""
    subscription = request.user.active_subscription
    if not subscription or not subscription.is_valid:
        return redirect("subscriptions:plans")

    category = get_object_or_404(Category, slug=category_slug, is_active=True)
    templates = category.templates.filter(is_active=True)
    return render(
        request,
        "orders/step2_template.html",
        {
            "category": category,
            "templates": templates,
        },
    )


@login_required
def select_template_view(request):
    """Handle template selection from category page with radio buttons."""
    if request.method != "GET":
        return redirect("orders:new_order")

    template_id = request.GET.get("template_id")
    if not template_id:
        messages.error(request, "Please select a template.")
        return redirect("orders:new_order")

    try:
        template = Template.objects.get(id=template_id, is_active=True)
    except Template.DoesNotExist:
        messages.error(request, "Template not found.")
        return redirect("orders:new_order")

    # Redirect to step 3 with the selected template
    return redirect("orders:new_order_step3_by_id", template_id=template_id)


@login_required
def new_order_step3_view(request, template_slug):
    """Step 3: Fill in domain + site details and confirm order (by template slug)."""
    subscription = request.user.active_subscription
    if not subscription or not subscription.is_valid:
        return redirect("subscriptions:plans")

    template = get_object_or_404(Template, slug=template_slug, is_active=True)

    if request.method == "POST":
        form = NewOrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.subscription = subscription
            order.template = template
            order.status = "pending"
            order.save()

            # Notify admin of new order
            from apps.notifications.utils import notify_admin_new_order

            notify_admin_new_order(order)

            messages.success(
                request,
                "Your order has been placed! We'll set up your site and email you the details.",
            )
            return redirect("orders:order_detail", pk=order.pk)
    else:
        form = NewOrderForm(
            initial={
                "template": template,
                "admin_email": request.user.email,
            }
        )

    return render(
        request,
        "orders/step3_details.html",
        {
            "template": template,
            "form": form,
            "subscription": subscription,
        },
    )


@login_required
def new_order_step3_by_id_view(request, template_id):
    """Step 3: Fill in domain + site details (by template ID - from new category selection)."""
    subscription = request.user.active_subscription
    if not subscription or not subscription.is_valid:
        return redirect("subscriptions:plans")

    template = get_object_or_404(Template, id=template_id, is_active=True)

    if request.method == "POST":
        form = NewOrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.subscription = subscription
            order.template = template
            order.status = "pending"
            order.save()

            # Notify admin of new order
            from apps.notifications.utils import notify_admin_new_order

            notify_admin_new_order(order)

            messages.success(
                request,
                "Your order has been placed! We'll set up your site and email you the details.",
            )
            return redirect("orders:order_detail", pk=order.pk)
    else:
        form = NewOrderForm(
            initial={
                "template": template,
                "admin_email": request.user.email,
            }
        )

    return render(
        request,
        "orders/step3_details.html",
        {
            "template": template,
            "form": form,
            "subscription": subscription,
        },
    )


@login_required
def check_domain_view(request):
    """AJAX view to check domain availability using Hostinger API."""
    if not HOSTINGER_AVAILABLE:
        return JsonResponse({"error": "Hostinger API not available", "icann": f"https://lookup.icann.org/en/lookup?name={request.GET.get('domain', '')}"}, status=500)

    domain = request.GET.get("domain", "").strip()
    if not domain:
        return JsonResponse({"error": "Domain is required"}, status=400)

    # Configure Hostinger API
    config = Configuration()
    config.api_key["X-API-Key"] = os.environ.get("HOSTINGER_API_KEY", "")
    if not config.api_key["X-API-Key"]:
        return JsonResponse({"error": "API key not configured"}, status=500)

    try:
        with ApiClient(config) as api_client:
            api_instance = DomainsAvailabilityApi(api_client)
            request_obj = DomainsV1AvailabilityAvailabilityRequest(domains=[domain])
            response = api_instance.check_domain_availability_v1(request_obj)
            # Parse response
            if response and hasattr(response, "data"):
                availability = response.data
                if isinstance(availability, list) and availability:
                    status = (
                        availability[0].available
                        if hasattr(availability[0], "available")
                        else False
                    )
                    return JsonResponse({"available": status})
                elif hasattr(availability, "available"):
                    return JsonResponse({"available": availability.available})
            # fallback link if API gave no usable result
            icann_url = f"https://lookup.icann.org/en/lookup?name={domain}"
            return JsonResponse(
                {"error": "Unable to check domain", "icann": icann_url}, status=500
            )
    except Exception as e:
        icann_url = f"https://lookup.icann.org/en/lookup?name={domain}"
        return JsonResponse({"error": str(e), "icann": icann_url}, status=500)


@login_required
def order_detail_view(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    delivery = getattr(order, "delivery", None)
    return render(
        request,
        "orders/order_detail.html",
        {
            "order": order,
            "delivery": delivery,
        },
    )


# AI Chat Import
from .chat_views import chat_endpoint
