import django.urls
from django.urls import path
from . import views
from .debug_views import debug_register_view, debug_profile_view

app_name = 'accounts'

urlpatterns = [
    path('register/', debug_register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', debug_profile_view, name='profile'),
    path('password-change/', views.password_change_view, name='password_change'),
]
