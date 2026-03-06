from django.urls import path
from . import views

app_name = "adminpanel"

urlpatterns = [
    path("", views.dashboard_view, name="dashboard"),
    path("orders/", views.orders_list_view, name="orders_list"),
    path("orders/<int:pk>/", views.order_detail_view, name="order_detail"),
    path("users/", views.users_list_view, name="users_list"),
    path(
        "fetch-wordpress-themes/",
        views.fetch_wordpress_themes_view,
        name="fetch_wordpress_themes",
    ),
]
