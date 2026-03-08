from django.urls import path
from . import views

app_name = "front"

urlpatterns = [
    path("", views.index_view, name="index"),
    path("about/", views.about_view, name="about"),
    path("privacy-policy/", views.privacy_policy_view, name="privacy_policy"),
    path("terms/", views.terms_view, name="terms"),
    path("refund-policy/", views.refund_policy_view, name="refund_policy"),
    path("contact/", views.contact_view, name="contact"),
]
