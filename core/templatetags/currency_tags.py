"""
Currency conversion template tags for TasteLocal.

Usage in templates:
    {% load currency_tags %}
    {{ price|convert_currency:request }}
    {{ price|currency_symbol:request }}
"""

from django import template
from core.models import CurrencyRate

register = template.Library()


@register.filter
def convert_currency(sgd_amount, request):
    """
    Convert SGD amount to the user's preferred currency.
    Checks session first (set by navbar selector), then user profile.
    Falls back to SGD if no preference is set or rate not found.
    """
    if not sgd_amount:
        return sgd_amount

    preferred = 'SGD'

    # Check session first (set by set_currency view for all users)
    if hasattr(request, 'session') and 'preferred_currency' in request.session:
        preferred = request.session['preferred_currency']
    # Fall back to user profile
    elif hasattr(request, 'user') and request.user.is_authenticated:
        if hasattr(request.user, 'tourist_profile'):
            try:
                preferred = request.user.tourist_profile.preferred_currency
            except Exception:
                pass

    if preferred == 'SGD':
        return f"S${sgd_amount:.2f}"

    try:
        rate = CurrencyRate.objects.get(
            currency_code=preferred, is_active=True
        )
        converted = rate.convert_from_sgd(sgd_amount)
        return f"{rate.currency_symbol}{converted:.2f}"
    except CurrencyRate.DoesNotExist:
        return f"S${sgd_amount:.2f}"


@register.simple_tag
def get_currency_symbol(request):
    """Get the currency symbol for the current user's preferred currency."""
    if hasattr(request, 'user') and request.user.is_authenticated:
        if hasattr(request.user, 'tourist_profile'):
            try:
                preferred = request.user.tourist_profile.preferred_currency
                if preferred != 'SGD':
                    rate = CurrencyRate.objects.get(
                        currency_code=preferred, is_active=True
                    )
                    return rate.currency_symbol
            except Exception:
                pass
    return 'S$'
