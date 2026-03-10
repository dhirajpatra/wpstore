"""
Custom admin panel for the site owner (not Django's built-in admin).
Restricted to staff users only.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.utils import timezone
from django import forms
from django.core.management import call_command
from apps.orders.models import Order, OrderDelivery
from apps.catalog.models import Template


def is_staff(user):
    return user.is_authenticated and user.is_staff


staff_required = user_passes_test(is_staff, login_url="/accounts/login/")


class OrderStatusForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ["status", "status_notes"]
        widgets = {"status_notes": forms.Textarea(attrs={"rows": 3})}


class DeliveryForm(forms.ModelForm):
    class Meta:
        model = OrderDelivery
        exclude = ["order", "created_at"]
        widgets = {
            "admin_remarks": forms.Textarea(attrs={"rows": 3}),
        }


@staff_required
def dashboard_view(request):
    pending_orders = Order.objects.filter(status="pending").order_by("created_at")
    in_progress_orders = Order.objects.filter(status="in_progress").order_by(
        "created_at"
    )
    recent_completed = Order.objects.filter(status="completed").order_by(
        "-completed_at"
    )[:10]

    # Count WordPress themes
    wordpress_themes_count = Template.objects.filter(is_from_wordpress=True).count()

    return render(
        request,
        "adminpanel/dashboard.html",
        {
            "pending_orders": pending_orders,
            "in_progress_orders": in_progress_orders,
            "recent_completed": recent_completed,
            "total_pending": pending_orders.count(),
            "total_in_progress": in_progress_orders.count(),
            "wordpress_themes_count": wordpress_themes_count,
        },
    )


@staff_required
def orders_list_view(request):
    status_filter = request.GET.get("status", "")
    orders = Order.objects.all().select_related("user", "template", "subscription")
    if status_filter:
        orders = orders.filter(status=status_filter)
    return render(
        request,
        "adminpanel/orders_list.html",
        {
            "orders": orders,
            "status_filter": status_filter,
            "status_choices": Order.STATUS_CHOICES,
        },
    )


@staff_required
def order_detail_view(request, pk):
    order = get_object_or_404(Order, pk=pk)
    delivery = getattr(order, "delivery", None)

    status_form = OrderStatusForm(instance=order)
    delivery_form = DeliveryForm(instance=delivery)

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "update_status":
            status_form = OrderStatusForm(request.POST, instance=order)
            if status_form.is_valid():
                old_status = order.status
                order = status_form.save(commit=False)
                if order.status == "completed" and not order.completed_at:
                    order.completed_at = timezone.now()
                order.save()
                if order.status != old_status:
                    from apps.notifications.utils import notify_user_order_status

                    notify_user_order_status(order)
                messages.success(
                    request, f"Order status updated to: {order.get_status_display()}"
                )
                return redirect("adminpanel:order_detail", pk=pk)

        elif action == "save_delivery":
            delivery_form = DeliveryForm(request.POST, instance=delivery)
            if delivery_form.is_valid():
                d = delivery_form.save(commit=False)
                d.order = order
                d.save()
                # Auto-mark as completed and notify user
                if order.status != "completed":
                    order.status = "completed"
                    order.completed_at = timezone.now()
                    order.save()
                    from apps.notifications.utils import notify_user_order_status

                    notify_user_order_status(order)
                messages.success(
                    request,
                    "Delivery details saved and client has been notified via email.",
                )
                return redirect("adminpanel:order_detail", pk=pk)

    return render(
        request,
        "adminpanel/order_detail.html",
        {
            "order": order,
            "delivery": delivery,
            "status_form": status_form,
            "delivery_form": delivery_form,
        },
    )


@staff_required
def users_list_view(request):
    from apps.accounts.models import User

    users = User.objects.all().prefetch_related("subscriptions", "orders")
    return render(request, "adminpanel/users_list.html", {"users": users})


@staff_required
def fetch_wordpress_themes_view(request):
    """Fetch and update WordPress themes in database"""
    if request.method != "POST":
        return redirect("adminpanel:dashboard")

    try:
        messages.info(
            request, "🚀 Fetching WordPress themes... this may take a minute."
        )

        # Run the management command with --clear to overwrite previous themes
        call_command("fetch_wordpress_themes", "--clear")

        # Count newly fetched themes
        wp_themes_count = Template.objects.filter(is_from_wordpress=True).count()

        messages.success(
            request,
            f"✅ Successfully fetched and stored WordPress themes! Total: {wp_themes_count}",
        )

    except Exception as e:
        messages.error(request, f"❌ Error fetching themes: {str(e)}")

    return redirect("adminpanel:dashboard")
