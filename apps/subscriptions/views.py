from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Plan, Subscription


def plans_view(request):
    plans = Plan.objects.filter(is_active=True)
    active_sub = None
    if request.user.is_authenticated:
        active_sub = request.user.active_subscription
    return render(request, 'subscriptions/plans.html', {
        'plans': plans,
        'active_sub': active_sub,
        'title': 'Choose a Plan',
    })


@login_required
def checkout_view(request, plan_slug):
    plan = get_object_or_404(Plan, slug=plan_slug, is_active=True)
    if request.method == 'POST':
        # TODO: Integrate Razorpay payment here
        # For now, directly activate (replace with payment verification in production)
        sub = Subscription.objects.create(
            user=request.user,
            plan=plan,
            status='active',
            amount_paid=plan.price,
        )
        messages.success(request, f'Successfully subscribed to {plan.name}!')
        return redirect('dashboard')
    return render(request, 'subscriptions/checkout.html', {
        'plan': plan,
        'title': f'Checkout: {plan.name}',
    })


@login_required
def my_subscription_view(request):
    subscriptions = Subscription.objects.filter(user=request.user)
    return render(request, 'subscriptions/my_subscription.html', {
        'subscriptions': subscriptions,
        'title': 'My Subscriptions',
    })


@login_required
def payment_verify_view(request):
    """
    Razorpay payment verification webhook/callback.
    TODO: Implement actual Razorpay signature verification here.
    """
    if request.method == 'POST':
        payment_id = request.POST.get('razorpay_payment_id')
        order_id = request.POST.get('razorpay_order_id')
        signature = request.POST.get('razorpay_signature')
        plan_slug = request.POST.get('plan_slug')

        # TODO: Verify signature with razorpay.utility.verify_payment_signature()
        # On success, activate subscription:
        plan = get_object_or_404(Plan, slug=plan_slug)
        sub = Subscription.objects.create(
            user=request.user,
            plan=plan,
            status='active',
            payment_id=payment_id,
            amount_paid=plan.price,
        )
        from apps.notifications.utils import notify_admin_new_subscription
        notify_admin_new_subscription(sub)
        messages.success(request, f'Payment successful! Subscribed to {plan.name}.')
        return redirect('orders:new_order')

    return redirect('subscriptions:plans')
