"""
Core views for TasteLocal platform.

Handles the homepage, error pages, and currency selection.
"""

from django.shortcuts import redirect, render
from django.db.models import Count, Q
from django.views.decorators.http import require_POST

from core.models import CurrencyRate
from venues.models import Venue, VenueCategory


def home(request):
    """
    Homepage view.
    Shows featured venues, category cards, discovery section, and search bar.
    """
    featured_venues = Venue.objects.filter(
        is_featured=True, is_active=True
    ).select_related('category').prefetch_related(
        'cuisine_types', 'photos'
    )[:6]

    # Categories with venue counts for "Explore by Category" section
    categories = VenueCategory.objects.annotate(
        venue_count=Count('venues', filter=Q(venues__is_active=True))
    ).order_by('name')

    context = {
        'featured_venues': featured_venues,
        'categories': categories,
    }
    return render(request, 'home.html', context)


@require_POST
def set_currency(request):
    """
    Set the user's preferred currency in the session.
    POST parameter: currency_code (ISO 4217).
    Redirects back to the referring page.
    """
    currency_code = request.POST.get('currency_code', 'SGD')

    # Validate the currency code exists
    if currency_code != 'SGD':
        if not CurrencyRate.objects.filter(
            currency_code=currency_code, is_active=True
        ).exists():
            currency_code = 'SGD'

    request.session['preferred_currency'] = currency_code

    # Also update user profile if authenticated tourist
    if request.user.is_authenticated and hasattr(request.user, 'tourist_profile'):
        try:
            profile = request.user.tourist_profile
            profile.preferred_currency = currency_code
            profile.save(update_fields=['preferred_currency'])
        except Exception:
            pass

    # Redirect back
    next_url = request.POST.get('next', request.META.get('HTTP_REFERER', '/'))
    return redirect(next_url)


def custom_404(request, exception):
    """Custom 404 error page."""
    return render(request, '404.html', status=404)


def custom_500(request):
    """Custom 500 error page."""
    return render(request, '500.html', status=500)

