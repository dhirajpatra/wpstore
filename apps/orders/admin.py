from django.contrib import admin
from .models import Order, OrderDelivery

class OrderDeliveryInline(admin.StackedInline):
    model = OrderDelivery
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'domain_name', 'template', 'status', 'created_at')
    list_filter = ('status',)
    inlines = [OrderDeliveryInline]
