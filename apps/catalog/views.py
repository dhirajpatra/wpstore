from django.shortcuts import render, get_object_or_404
from .models import Category, Template


def home_view(request):
    categories = Category.objects.filter(is_active=True)
    featured_templates = Template.objects.filter(is_active=True, is_featured=True)[:6]
    return render(request, 'catalog/home.html', {
        'categories': categories,
        'featured_templates': featured_templates,
    })


def categories_view(request):
    categories = Category.objects.filter(is_active=True)
    return render(request, 'catalog/categories.html', {'categories': categories})


def category_detail_view(request, slug):
    category = get_object_or_404(Category, slug=slug, is_active=True)
    templates = category.templates.filter(is_active=True)
    return render(request, 'catalog/category_detail.html', {
        'category': category,
        'templates': templates,
    })


def template_detail_view(request, slug):
    template = get_object_or_404(Template, slug=slug, is_active=True)
    return render(request, 'catalog/template_detail.html', {'template': template})
