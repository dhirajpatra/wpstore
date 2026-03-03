from django.urls import path
from . import views

app_name = 'catalog'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('categories/', views.categories_view, name='categories'),
    path('categories/<slug:slug>/', views.category_detail_view, name='category_detail'),
    path('templates/<slug:slug>/', views.template_detail_view, name='template_detail'),
]
