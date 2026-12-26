
from django.contrib import admin
from .models import DesignRequest


@admin.register(DesignRequest)
class DesignRequestAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'title',
        'user',
        'quantity',
        'budget',
        'status',
        'created_at',
    )

    list_filter = (
        'status',
        'created_at',
    )

    search_fields = (
        'title',
        'user__username',
        'user__email',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
    )

    list_editable = ('status',)

    ordering = ('-created_at',)
