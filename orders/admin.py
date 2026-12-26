
from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = (
        'product_name',
        'price',
        'quantity',
        'subtotal',
    )


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'full_name',
        'total_amount',
        'status',
        'created_at',
    )

    list_filter = ('status', 'created_at')
    search_fields = (
        'user__username',
        'full_name',
        'phone_number',
    )

    readonly_fields = ('created_at', 'updated_at')
    inlines = [OrderItemInline]


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'order',
        'product_name',
        'price',
        'quantity',
        'subtotal',
    )

    search_fields = ('product_name',)
