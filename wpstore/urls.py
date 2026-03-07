from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path("", include("apps.front.urls")),
    path("django-admin/", admin.site.urls),
    path("accounts/", include("apps.accounts.urls")),
    path(
        "subscriptions/", include("apps.subscriptions.urls", namespace="subscriptions")
    ),
    path("catalog/", include("apps.catalog.urls")),
    path("orders/", include("apps.orders.urls", namespace="orders")),
    path("notifications/", include("apps.notifications.urls")),
    path("admin-panel/", include("apps.adminpanel.urls", namespace="adminpanel")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
