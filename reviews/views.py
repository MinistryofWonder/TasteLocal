"""
Review views for TasteLocal platform.

Handles review submission by tourists and vendor responses.
Updates denormalized rating on Venue after each review.
"""

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Avg

from .models import Review, VendorResponse
from .forms import ReviewForm, VendorResponseForm
from venues.models import Venue
from accounts.decorators import tourist_required, vendor_required


def _update_venue_rating(venue):
    """Update denormalized rating and review count on venue."""
    stats = venue.reviews.aggregate(avg=Avg('rating'))
    venue.avg_rating = round(stats['avg'] or 0, 2)
    venue.total_reviews = venue.reviews.count()
    venue.save(update_fields=['avg_rating', 'total_reviews'])


@tourist_required
def review_create(request, slug):
    """Submit a review for a venue."""
    venue = get_object_or_404(Venue, slug=slug, is_active=True)

    # Check if user already reviewed
    if Review.objects.filter(venue=venue, tourist=request.user).exists():
        messages.warning(request, 'You have already reviewed this venue.')
        return redirect('venue_detail', slug=slug)

    if request.method == 'POST':
        form = ReviewForm(request.POST, request.FILES)
        if form.is_valid():
            review = form.save(commit=False)
            review.venue = venue
            review.tourist = request.user
            review.save()

            # Update venue rating
            _update_venue_rating(venue)

            messages.success(request, 'Thank you for your review!')
            return redirect('venue_detail', slug=slug)
    else:
        form = ReviewForm()

    return render(request, 'reviews/review_create.html', {
        'form': form,
        'venue': venue,
    })


@vendor_required
def vendor_respond(request, review_id):
    """Vendor responds to a review."""
    review = get_object_or_404(
        Review.objects.select_related('venue', 'venue__vendor'),
        pk=review_id
    )

    # Verify vendor owns the venue
    try:
        if review.venue.vendor != request.user.vendor_profile:
            messages.error(request, 'Access denied.')
            return redirect('vendor_dashboard')
    except Exception:
        return redirect('vendor_dashboard')

    # Check if already responded
    if hasattr(review, 'vendor_response'):
        messages.warning(request, 'You have already responded to this review.')
        return redirect('venue_manage', slug=review.venue.slug)

    if request.method == 'POST':
        form = VendorResponseForm(request.POST)
        if form.is_valid():
            response = form.save(commit=False)
            response.review = review
            response.vendor = request.user.vendor_profile
            response.save()
            messages.success(request, 'Response posted!')
            return redirect('venue_manage', slug=review.venue.slug)
    else:
        form = VendorResponseForm()

    return render(request, 'reviews/vendor_respond.html', {
        'form': form,
        'review': review,
    })
