"""
Core models for TasteLocal platform.

Contains shared/utility models used across the application,
including the CurrencyRate model for the currency converter feature.
"""

from django.db import models


class CurrencyRate(models.Model):
    """
    Stores exchange rates from SGD to other currencies.

    For the capstone project, rates are manually maintained via Django admin.
    Future enhancement: Integrate with a live exchange rate API (Fixer.io, etc.)
    for automatic daily updates.

    Supports ISS-005: Stale currency rate detection.
    """
    currency_code = models.CharField(
        max_length=3,
        unique=True,
        help_text='ISO 4217 currency code (e.g., USD, EUR, GBP).'
    )
    currency_name = models.CharField(
        max_length=50,
        help_text='Full currency name (e.g., "US Dollar").'
    )
    currency_symbol = models.CharField(
        max_length=5,
        help_text='Currency symbol (e.g., "$", "£", "¥").'
    )
    rate_from_sgd = models.DecimalField(
        max_digits=12,
        decimal_places=6,
        help_text='Exchange rate: 1 SGD = X foreign currency.'
    )
    last_updated = models.DateTimeField(
        auto_now=True,
        help_text='Last time this rate was updated.'
    )
    is_active = models.BooleanField(
        default=True,
        help_text='Whether this currency is available for selection.'
    )

    class Meta:
        db_table = 'currency_rates'
        verbose_name = 'Currency Rate'
        verbose_name_plural = 'Currency Rates'
        ordering = ['currency_code']

    def __str__(self):
        return f"{self.currency_code} ({self.currency_name})"

    def convert_from_sgd(self, sgd_amount):
        """Convert an SGD amount to this currency."""
        return round(float(sgd_amount) * float(self.rate_from_sgd), 2)
