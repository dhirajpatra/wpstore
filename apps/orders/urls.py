from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('new/', views.new_order_step1_view, name='new_order'),
    path('new/category/<slug:category_slug>/', views.new_order_step2_view, name='new_order_step2'),
    path('new/template/<slug:template_slug>/', views.new_order_step3_view, name='new_order_step3'),
    path('<int:pk>/', views.order_detail_view, name='order_detail'),
]
