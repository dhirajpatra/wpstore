from django.urls import path
from . import views

app_name = 'notifications'

urlpatterns = [
    path('', views.notifications_view, name='list'),
    path('unread-count/', views.unread_count_view, name='unread_count'),
]
