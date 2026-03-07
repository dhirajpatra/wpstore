"""
QUICK START GUIDE - Using Repositories in WPStore

This file shows practical examples of how to use the repository pattern
in your WPStore views and services.
"""

# ─────────────────────────────────────────────────────────────────────────────
# EXAMPLE 1: Fetching Plans for Display
# ─────────────────────────────────────────────────────────────────────────────


def plans_view(request):
    """Display available subscription plans."""
    from core.db.repositories import get_plan_repo

    repo = get_plan_repo()
    plans = repo.get_active_plans()

    return render(
        request,
        "subscriptions/plans.html",
        {"plans": plans, "title": "Choose Your Plan"},
    )


# ─────────────────────────────────────────────────────────────────────────────
# EXAMPLE 2: Creating a Subscription (Payment Flow)
# ─────────────────────────────────────────────────────────────────────────────


def checkout_view(request, plan_slug, billing="yearly"):
    """Handle subscription checkout and payment."""
    from core.db.repositories import get_subscription_repo, get_plan_repo
    from django.conf import settings
    import razorpay

    plan_repo = get_plan_repo()
    sub_repo = get_subscription_repo()

    # Get the plan
    plan = plan_repo.read(plan_slug)
    if not plan:
        messages.error(request, "Plan not found.")
        return redirect("subscriptions:plans")

    # Check if user already has active subscription
    existing = sub_repo.get_active_for_user(str(request.user.id))
    if existing:
        messages.info(request, "You already have an active subscription.")
        return redirect("subscriptions:my_subscription")

    # Create subscription in pending state
    sub_id = sub_repo.create(
        user_id=str(request.user.id),
        plan_id=plan_slug,
        status="pending_payment",
        billing_cycle=billing,
        amount_paid=0,
    )

    # Create Razorpay order (if needed)
    if billing == "yearly":
        client = razorpay.Client(
            auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
        )
        amount_paise = int(plan.get("price", 0) * 100)
        order = client.order.create(
            data={
                "amount": amount_paise,
                "currency": "INR",
                "receipt": f"sub_{sub_id}",
            }
        )

        context = {
            "plan": plan,
            "subscription_id": sub_id,
            "order_id": order["id"],
            "razorpay_key": settings.RAZORPAY_KEY_ID,
            "amount": amount_paise,
        }
        return render(request, "subscriptions/checkout.html", context)

    # Free trial - activate immediately
    sub_repo.update(
        sub_id,
        status="active",
        started_at=datetime.utcnow(),
        expires_at=datetime.utcnow() + timedelta(days=3),
    )

    messages.success(request, "Free trial activated!")
    return redirect("orders:dashboard")


# ─────────────────────────────────────────────────────────────────────────────
# EXAMPLE 3: Getting User's Subscriptions
# ─────────────────────────────────────────────────────────────────────────────


def my_subscription_view(request):
    """Show user's current and past subscriptions."""
    from core.db.repositories import get_subscription_repo

    repo = get_subscription_repo()

    # Get all subscriptions for user
    subscriptions = repo.get_user_subscriptions(str(request.user.id))

    return render(
        request,
        "subscriptions/my_subscription.html",
        {
            "subscriptions": subscriptions,
        },
    )


# ─────────────────────────────────────────────────────────────────────────────
# EXAMPLE 4: Managing Orders
# ─────────────────────────────────────────────────────────────────────────────


def new_order_view(request):
    """Create a new order."""
    from core.db.repositories import get_order_repo, get_template_repo

    order_repo = get_order_repo()
    template_repo = get_template_repo()

    if request.method == "POST":
        # Create new order
        order_id = order_repo.create(
            user_id=str(request.user.id),
            domain_name=request.POST.get("domain_name"),
            template_id=request.POST.get("template_id"),
            site_title=request.POST.get("site_title"),
            admin_email=request.POST.get("admin_email"),
            status="pending",
        )

        messages.success(request, "Order created successfully!")
        return redirect("orders:dashboard")

    # GET - Show form with available templates
    templates = template_repo.get_active_templates()

    return render(
        request,
        "orders/create_order.html",
        {
            "templates": templates,
        },
    )


def update_order_status_view(request, order_id):
    """Update order status (admin only)."""
    from core.db.repositories import get_order_repo

    if not request.user.is_staff:
        return HttpResponseForbidden()

    order_repo = get_order_repo()

    new_status = request.POST.get("status")
    success = order_repo.update(
        order_id, status=new_status, status_notes=request.POST.get("notes", "")
    )

    if success:
        messages.success(request, f"Order status updated to {new_status}")
    else:
        messages.error(request, "Failed to update order status")

    return redirect("adminpanel:orders")


# ─────────────────────────────────────────────────────────────────────────────
# EXAMPLE 5: Working with Notifications
# ─────────────────────────────────────────────────────────────────────────────


def notifications_view(request):
    """Show user's notifications."""
    from core.db.repositories import get_notification_repo

    notif_repo = get_notification_repo()

    # Get unread notifications
    unread = notif_repo.get_unread_for_user(str(request.user.id))

    # Get all recent notifications
    all_notifs = notif_repo.get_user_notifications(str(request.user.id), limit=50)

    return render(
        request,
        "notifications/list.html",
        {
            "unread": unread,
            "notifications": all_notifs,
            "unread_count": len(unread),
        },
    )


def mark_notification_read(request, notif_id):
    """Mark notification as read."""
    from core.db.repositories import get_notification_repo

    repo = get_notification_repo()
    success = repo.update(notif_id, is_read=True)

    return JsonResponse(
        {
            "success": success,
            "message": "Marked as read" if success else "Failed to update",
        }
    )


# ─────────────────────────────────────────────────────────────────────────────
# EXAMPLE 6: Admin Dashboard
# ─────────────────────────────────────────────────────────────────────────────


def admin_dashboard_view(request):
    """Show admin dashboard with key statistics."""
    from core.db.repositories import (
        get_user_repo,
        get_order_repo,
        get_subscription_repo,
    )

    user_repo = get_user_repo()
    order_repo = get_order_repo()
    sub_repo = get_subscription_repo()

    # Get statistics
    total_users = user_repo.count()
    pending_orders = order_repo.count(filters={"status": "pending"})
    active_subscriptions = sub_repo.count(filters={"status": "active"})

    # Get recent orders
    pending_orders_list = order_repo.list(filters={"status": "pending"}, limit=10)

    return render(
        request,
        "adminpanel/dashboard.html",
        {
            "total_users": total_users,
            "pending_orders": pending_orders,
            "active_subscriptions": active_subscriptions,
            "recent_orders": pending_orders_list,
        },
    )


# ─────────────────────────────────────────────────────────────────────────────
# EXAMPLE 7: User Registration (with Automatic Free Trial)
# ─────────────────────────────────────────────────────────────────────────────


def register_view(request):
    """Register new user and create free trial subscription."""
    from core.db.repositories import get_subscription_repo, get_plan_repo
    from django.contrib.auth import authenticate, login

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()

            # Get the plan from query params
            plan_slug = request.GET.get("plan", "starter")
            plan_repo = get_plan_repo()
            plan = plan_repo.read(plan_slug)

            if plan:
                # Create free trial subscription
                sub_repo = get_subscription_repo()
                sub_repo.create(
                    user_id=str(user.id),
                    plan_id=plan_slug,
                    status="active",
                    billing_cycle="free",
                    started_at=datetime.utcnow(),
                    expires_at=datetime.utcnow() + timedelta(days=3),
                )

            # Log user in
            login(request, user)
            messages.success(request, "Account created! Enjoy your 3-day free trial.")
            return redirect("orders:dashboard")
    else:
        form = RegisterForm()

    return render(request, "accounts/register.html", {"form": form})


# ─────────────────────────────────────────────────────────────────────────────
# EXAMPLE 8: Batch Operations
# ─────────────────────────────────────────────────────────────────────────────


def bulk_create_notifications(
    user_ids: list, message: str, title: str = "New Notification"
):
    """Create notifications for multiple users at once."""
    from core.db.repositories import get_notification_repo

    repo = get_notification_repo()

    # Prepare notification documents
    notifications = [
        {
            "user_id": user_id,
            "title": title,
            "message": message,
            "is_read": False,
        }
        for user_id in user_ids
    ]

    # Batch create
    notif_ids = repo.batch_create(notifications)

    return {
        "created": len(notif_ids),
        "ids": notif_ids,
    }


def bulk_update_order_status(order_ids: list, new_status: str):
    """Update status for multiple orders."""
    from core.db.repositories import get_order_repo

    repo = get_order_repo()

    # Prepare updates
    updates = [
        {
            "id": order_id,
            "status": new_status,
        }
        for order_id in order_ids
    ]

    # Batch update
    success = repo.batch_update(updates)

    return {
        "success": success,
        "count": len(order_ids) if success else 0,
    }


# ─────────────────────────────────────────────────────────────────────────────
# EXAMPLE 9: Advanced Filtering
# ─────────────────────────────────────────────────────────────────────────────


def sales_report_view(request):
    """Generate sales report with advanced filtering."""
    from core.db.repositories import get_subscription_repo
    from datetime import datetime, timedelta

    repo = get_subscription_repo()

    # Get subscriptions from last 30 days
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)

    recent_subs = repo.list(
        filters={"status": "active", "created_at": {">=": thirty_days_ago}},
        limit=None,  # Get all matching
    )

    # Calculate revenue
    total_revenue = sum(sub.get("amount_paid", 0) for sub in recent_subs)

    return JsonResponse(
        {
            "period": "Last 30 days",
            "subscription_count": len(recent_subs),
            "total_revenue": float(total_revenue),
            "average_per_subscription": (
                float(total_revenue / len(recent_subs)) if recent_subs else 0
            ),
        }
    )


# ─────────────────────────────────────────────────────────────────────────────
# EXAMPLE 10: Error Handling
# ─────────────────────────────────────────────────────────────────────────────


def safe_update_subscription(sub_id, **updates):
    """Safely update a subscription with error handling."""
    from core.db.repositories import get_subscription_repo

    try:
        repo = get_subscription_repo()

        # Check if exists first
        if not repo.exists(sub_id):
            return {
                "success": False,
                "error": "Subscription not found",
                "code": "NOT_FOUND",
            }

        # Try to update
        success = repo.update(sub_id, **updates)

        if success:
            return {
                "success": True,
                "message": "Subscription updated successfully",
            }
        else:
            return {
                "success": False,
                "error": "Failed to update subscription",
                "code": "UPDATE_FAILED",
            }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "code": "EXCEPTION",
        }


# ─────────────────────────────────────────────────────────────────────────────
# KEY POINTS TO REMEMBER
# ─────────────────────────────────────────────────────────────────────────────

"""
1. GET REPOSITORIES
   repo = get_plan_repo()        # Use the getter function
   
2. COMMON OPERATIONS
   repo.create(**data)           # Returns ID
   repo.read(id)                 # Returns dict or None
   repo.update(id, **data)       # Returns bool
   repo.delete(id)               # Returns bool
   repo.list(filters={}, limit=10)  # Returns list
   repo.count(filters={})        # Returns int
   repo.exists(id)               # Returns bool
   
3. ERROR HANDLING
   Always check return values:   # Only create() returns ID
   - read() returns None if not found
   - update/delete return False on error
   - list() returns empty list if no matches
   
4. TIMESTAMPS
   Automatically handled:
   - created_at: Set on create
   - updated_at: Set on create & update
   
5. FILTERING
   Simple:    filters={'status': 'active'}
   Operators: filters={'price': {'>': 1000}}
   Array:     filters={'features': {'array-contains': 'ssl'}}
   
6. BATCH OPERATIONS
   Create: repo.batch_create([{...}, {...}])  # Returns list of IDs
   Update: repo.batch_update([{'id': '1', 'status': 'done'}])
   Delete: repo.batch_delete(['id1', 'id2', 'id3'])
"""
