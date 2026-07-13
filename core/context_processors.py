"""
Context processors for TasteLocal platform.

Makes currency rates and user currency preference available
in all templates for the navbar currency selector.
"""

from core.models import CurrencyRate


def currency_context(request):
    """
    Add currency rates and current selection to template context.
    Available in all templates via settings.TEMPLATES context_processors.
    """
    preferred = 'SGD'

    # Check session first
    if 'preferred_currency' in request.session:
        preferred = request.session['preferred_currency']
    # Fall back to user profile
    elif hasattr(request, 'user') and request.user.is_authenticated:
        if hasattr(request.user, 'tourist_profile'):
            try:
                preferred = request.user.tourist_profile.preferred_currency
            except Exception:
                pass

    currencies = CurrencyRate.objects.filter(is_active=True).order_by('currency_code')

    return {
        'available_currencies': currencies,
        'current_currency': preferred,
    }
