from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from django.http import JsonResponse
import razorpay
from .models import Plan, Subscription


def plans_view(request):
    plans = Plan.objects.filter(is_active=True)
    for plan in plans:
        plan.discounted_price = (plan.price * 10) / 12
    active_sub = None
    if request.user.is_authenticated:
        active_sub = request.user.active_subscription
    return render(
        request,
        "subscriptions/plans.html",
        {
            "plans": plans,
            "active_sub": active_sub,
            "title": "Choose a Plan",
        },
    )


@login_required
def checkout_view(request, plan_slug, billing="yearly"):
    plan = get_object_or_404(Plan, slug=plan_slug, is_active=True)

    # Validate billing
    if billing not in ["free", "yearly"]:
        messages.error(request, "Invalid billing option.")
        return redirect("subscriptions:plans")

    # Check if user already has active subscription
    if request.user.active_subscription:
        messages.info(request, "You already have an active subscription.")
        return redirect("subscriptions:my_subscription")

    if billing == "free":
        # Create free trial subscription
        from django.utils import timezone
        from datetime import timedelta

        subscription = Subscription.objects.create(
            user=request.user,
            plan=plan,
            status="active",
            amount_paid=0,
            billing_cycle="free",
            started_at=timezone.now(),
            expires_at=timezone.now() + timedelta(days=3),
        )
        messages.success(request, "Free trial activated! Enjoy 3 days of service.")
        return redirect("orders:dashboard")

    # For yearly, proceed with payment
    # Check if Razorpay is configured
    if not settings.RAZORPAY_KEY_ID or not settings.RAZORPAY_KEY_SECRET:
        messages.error(
            request, "Payment gateway is not configured. Please contact support."
        )
        return redirect("subscriptions:plans")

    try:
        # Create Razorpay client
        client = razorpay.Client(
            auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
        )

        # Calculate amount
        total_price = (plan.price * 10) / 12
        amount_paise = int(total_price * 100)
        title_suffix = " (Yearly)"

        # Create subscription in pending state
        subscription = Subscription.objects.create(
            user=request.user,
            plan=plan,
            status="pending_payment",
            amount_paid=0,  # Will be updated after payment
            billing_cycle=billing,
        )

        # Create Razorpay order
        order_data = {
            "amount": amount_paise,  # Amount in paise
            "currency": "INR",
            "receipt": f"sub_{subscription.id}",
            "payment_capture": 1,  # Auto capture
        }
        order = client.order.create(data=order_data)

        # Update subscription with order ID
        subscription.payment_id = order["id"]
        subscription.save()

        context = {
            "plan": plan,
            "subscription": subscription,
            "billing": billing,
            "total_price": total_price,
            "razorpay_key": settings.RAZORPAY_KEY_ID,
            "amount_paise": order_data["amount"],
            "order_id": order["id"],
            "title": f"Checkout: {plan.name}{title_suffix}",
        }
        return render(request, "subscriptions/checkout.html", context)

    except razorpay.errors.BadRequestError as e:
        # Clean up the pending subscription
        if "subscription" in locals():
            subscription.delete()
        messages.error(
            request,
            f"Payment setup failed: {str(e)}. Please try again or contact support.",
        )
        return redirect("subscriptions:plans")
    except Exception as e:
        # Clean up the pending subscription
        if "subscription" in locals():
            subscription.delete()
        messages.error(
            request, f"An unexpected error occurred: {str(e)}. Please try again."
        )
        return redirect("subscriptions:plans")


@login_required
def my_subscription_view(request):
    # Only show the latest subscription attempt/active subscription
    subscriptions = Subscription.objects.filter(user=request.user).order_by("-created_at")[:1]
    return render(
        request,
        "subscriptions/my_subscription.html",
        {
            "subscriptions": subscriptions,
            "title": "My Subscriptions",
        },
    )


@login_required
def payment_verify_view(request):
    """
    Razorpay payment verification callback.
    """
    if request.method == "POST":
        payment_id = request.POST.get("razorpay_payment_id")
        order_id = request.POST.get("razorpay_order_id")
        signature = request.POST.get("razorpay_signature")
        subscription_id = request.POST.get("subscription_id")

        # Get the subscription
        try:
            subscription = Subscription.objects.get(
                id=subscription_id, user=request.user
            )
        except Subscription.DoesNotExist:
            return JsonResponse({"status": "error", "message": "Invalid subscription."})

        # Verify payment signature
        client = razorpay.Client(
            auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
        )
        params_dict = {
            "razorpay_order_id": order_id,
            "razorpay_payment_id": payment_id,
            "razorpay_signature": signature,
        }

        try:
            client.utility.verify_payment_signature(params_dict)
        except razorpay.errors.SignatureVerificationError:
            return JsonResponse(
                {"status": "error", "message": "Payment verification failed."}
            )

        # Payment verified, activate subscription
        from django.utils import timezone
        from datetime import timedelta

        subscription.status = "active"
        subscription.payment_id = payment_id
        # Set amount_paid based on billing_cycle
        if subscription.billing_cycle == "yearly":
            subscription.amount_paid = (subscription.plan.price * 10) / 12
            days = 365
        else:
            # This should not happen for paid subscriptions
            subscription.amount_paid = 0
            days = 0

        subscription.expires_at = timezone.now() + timedelta(days=days)

        subscription.save()

        # Notify admin
        from apps.notifications.utils import notify_admin_new_subscription

        notify_admin_new_subscription(subscription)

        return JsonResponse(
            {
                "status": "success",
                "message": f"Payment successful! Subscribed to {subscription.plan.name}.",
                "redirect": "/orders/new/",
            }
        )

    return JsonResponse({"status": "error", "message": "Invalid request method."})
