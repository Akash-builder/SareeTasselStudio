
from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'order',
        'payment_method',
        'payment_status',
        'amount',
        'transaction_id',
        'paid_at',
        'created_at',
    )

    list_filter = (
        'payment_method',
        'payment_status',
        'created_at',
    )

    search_fields = (
        'transaction_id',
        'order__id',
        'order__user__username',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
    )

    ordering = ('-created_at',)
