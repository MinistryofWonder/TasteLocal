"""
Booking views for TasteLocal platform.

Handles tourist booking creation, listing, and cancellation,
plus vendor booking management (confirm/reject/complete).
"""

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .models import Booking
from .forms import BookingForm
from venues.models import Venue
from accounts.decorators import tourist_required, vendor_required


@tourist_required
def booking_create(request, slug):
    """Create a booking for a venue."""
    venue = get_object_or_404(Venue, slug=slug, is_active=True)

    if not venue.accepts_reservations:
        messages.warning(request, 'This venue does not accept reservations.')
        return redirect('venue_detail', slug=slug)

    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.tourist = request.user
            booking.venue = venue
            booking.save()
            messages.success(
                request,
                f'Booking request sent for {venue.name} on '
                f'{booking.booking_date} at {booking.booking_time}!'
            )
            return redirect('booking_list')
    else:
        form = BookingForm()

    return render(request, 'bookings/booking_create.html', {
        'form': form,
        'venue': venue,
    })


@tourist_required
def booking_list(request):
    """List all bookings for the current tourist."""
    bookings = Booking.objects.filter(
        tourist=request.user
    ).select_related('venue', 'venue__category').order_by('-booking_date')

    context = {
        'bookings': bookings,
        'upcoming': bookings.filter(status__in=['pending', 'confirmed']),
        'past': bookings.filter(status__in=['completed', 'cancelled', 'no_show']),
    }
    return render(request, 'bookings/booking_list.html', context)


@tourist_required
def booking_cancel(request, pk):
    """Cancel a booking."""
    booking = get_object_or_404(Booking, pk=pk, tourist=request.user)

    if booking.status in ['pending', 'confirmed']:
        booking.status = 'cancelled'
        booking.save()
        messages.info(request, 'Booking cancelled.')
    else:
        messages.warning(request, 'This booking cannot be cancelled.')

    return redirect('booking_list')


@vendor_required
def booking_manage(request, pk, action):
    """
    Vendor action on a booking: confirm, reject, or complete.
    """
    booking = get_object_or_404(
        Booking.objects.select_related('venue'),
        pk=pk
    )

    # Verify vendor owns this venue
    try:
        if booking.venue.vendor != request.user.vendor_profile:
            messages.error(request, 'Access denied.')
            return redirect('vendor_dashboard')
    except Exception:
        return redirect('vendor_dashboard')

    if action == 'confirm' and booking.status == 'pending':
        booking.status = 'confirmed'
        booking.save()
        messages.success(request, f'Booking confirmed for {booking.tourist.get_full_name()}.')
    elif action == 'reject' and booking.status == 'pending':
        booking.status = 'cancelled'
        booking.save()
        messages.info(request, 'Booking rejected.')
    elif action == 'complete' and booking.status == 'confirmed':
        booking.status = 'completed'
        booking.save()
        messages.success(request, 'Booking marked as completed.')
    else:
        messages.warning(request, 'Invalid action for this booking status.')

    return redirect('vendor_dashboard')
