"""Admin configuration for core app."""

from django.contrib import admin
from .models import CurrencyRate


@admin.register(CurrencyRate)
class CurrencyRateAdmin(admin.ModelAdmin):
    list_display = ('currency_code', 'currency_name', 'currency_symbol',
                    'rate_from_sgd', 'last_updated', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('currency_code', 'currency_name')
