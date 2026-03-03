"""
Notification utility functions.
Handles both in-app notifications and email notifications.
Can be extracted into a standalone notification microservice later.
"""
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string


def create_notification(user, title, message, notification_type='general'):
    """Create an in-app notification for a user."""
    from .models import Notification
    return Notification.objects.create(
        user=user,
        title=title,
        message=message,
        notification_type=notification_type,
    )


def send_email_notification(subject, recipient_email, template_name, context):
    """Generic email sender using HTML templates."""
    try:
        html_message = render_to_string(f'emails/{template_name}', context)
        send_mail(
            subject=subject,
            message='',  # plain text fallback
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[recipient_email],
            html_message=html_message,
            fail_silently=False,
        )
    except Exception as e:
        print(f"[EMAIL ERROR] Failed to send to {recipient_email}: {e}")


def notify_admin_new_order(order):
    """Notify admin when a new order is placed."""
    subject = f"[WPStore] New Order #{order.pk} — {order.domain_name}"
    send_email_notification(
        subject=subject,
        recipient_email=settings.ADMIN_EMAIL,
        template_name='admin_new_order.html',
        context={'order': order, 'site_url': settings.SITE_URL},
    )


def notify_admin_new_subscription(subscription):
    """Notify admin when a new subscription is activated."""
    subject = f"[WPStore] New Subscription — {subscription.user.username} ({subscription.plan.name})"
    send_email_notification(
        subject=subject,
        recipient_email=settings.ADMIN_EMAIL,
        template_name='admin_new_subscription.html',
        context={'subscription': subscription, 'site_url': settings.SITE_URL},
    )


def notify_user_order_status(order):
    """Notify user when admin updates their order status."""
    titles = {
        'in_progress': 'Your site setup has started!',
        'completed': 'Your site is live!',
        'failed': 'There was an issue with your order',
    }
    title = titles.get(order.status, f'Order #{order.pk} updated')
    create_notification(order.user, title, f"Order for {order.domain_name} is now {order.status}.", f"order_{order.status}")

    if order.status == 'completed':
        delivery = getattr(order, 'delivery', None)
        send_email_notification(
            subject=f"Your site {order.domain_name} is live!",
            recipient_email=order.user.email,
            template_name='user_order_completed.html',
            context={'order': order, 'delivery': delivery, 'site_url': settings.SITE_URL},
        )
    else:
        send_email_notification(
            subject=f"Order #{order.pk} update: {order.status}",
            recipient_email=order.user.email,
            template_name='user_order_status.html',
            context={'order': order, 'site_url': settings.SITE_URL},
        )
