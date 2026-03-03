from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static


def home_view(request):
    from django.shortcuts import render
    from apps.catalog.models import Category
    categories = Category.objects.filter(is_active=True)
    steps = [
        {'icon': '📋', 'title': '1. Choose a Plan', 'desc': 'Pick a subscription that fits your needs.'},
        {'icon': '🎨', 'title': '2. Pick Template', 'desc': 'Browse WooCommerce templates by niche.'},
        {'icon': '🌐', 'title': '3. Enter Domain', 'desc': 'Tell us your domain name.'},
        {'icon': '🚀', 'title': '4. We Set It Up', 'desc': 'We deploy your store and email credentials.'},
    ]
    return render(request, 'home.html', {'categories': categories, 'steps': steps})


urlpatterns = [
    path('', home_view, name='home'),
    path('django-admin/', admin.site.urls),
    path('accounts/', include('apps.accounts.urls')),
    path('subscriptions/', include('apps.subscriptions.urls', namespace='subscriptions')),
    path('catalog/', include('apps.catalog.urls')),
    path('orders/', include('apps.orders.urls', namespace='orders')),
    path('notifications/', include('apps.notifications.urls')),
    path('admin-panel/', include('apps.adminpanel.urls', namespace='adminpanel')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
