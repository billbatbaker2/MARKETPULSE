
from django.contrib import admin

from .models import (
    PriceThresholdAlert,
    PriceNotification
)


@admin.register(PriceThresholdAlert)
class PriceThresholdAlertAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'commodity',
        'market',
        'condition',
        'threshold_price',
        'is_active',
        'created_at'
    )

    list_filter = (
        'condition',
        'is_active',
        'commodity'
    )

    search_fields = (
        'user__username',
        'commodity__name'
    )


@admin.register(PriceNotification)
class PriceNotificationAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'alert',
        'observed_price',
        'is_read',
        'created_at'
    )

    list_filter = (
        'is_read',
        'created_at'
    )

    search_fields = (
        'user__username',
        'message'
    )
