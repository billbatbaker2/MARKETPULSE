
from django.contrib import admin
from .models import Commodity, Market, Unit, PriceObservation, Alert, UserProfile

@admin.register(Commodity)
class CommodityAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'is_active')
    search_fields = ('name', 'category')
    list_filter = ('category', 'is_active')


@admin.register(Market)
class MarketAdmin(admin.ModelAdmin):
    list_display = ('name', 'location', 'is_active')
    search_fields = ('name', 'location')
    list_filter = ('is_active',)


@admin.register(Unit)
class UnitAdmin(admin.ModelAdmin):
    list_display = ('name', 'abbreviation')
    search_fields = ('name', 'abbreviation')


@admin.register(PriceObservation)
class PriceObservationAdmin(admin.ModelAdmin):
    list_display = (
        'commodity',
        'market',
        'price',
        'unit',
        'availability',
        'verification_status',
        'observed_at',
    )

    list_filter = (
        'verification_status',
        'availability',
        'market',
        'commodity',
    )

    search_fields = (
        'commodity__name',
        'market__name',
        'notes',
    )

    readonly_fields = ('submitted_at',)


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = (
        'commodity',
        'market',
        'alert_type',
        'created_at',
        'is_active',
    )

    list_filter = ('alert_type', 'is_active', 'market')
    search_fields = ('message', 'commodity__name', 'market__name')

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'created_at')
    list_filter = ('role',)
    search_fields = ('user__username', 'user__email')
