from django.urls import path
from . import views

app_name = 'subscriptions'

urlpatterns = [
    path('', views.plans_view, name='plans'),
    path('checkout/<slug:plan_slug>/', views.checkout_view, name='checkout'),
    path('payment/verify/', views.payment_verify_view, name='payment_verify'),
    path('my/', views.my_subscription_view, name='my_subscription'),
]
