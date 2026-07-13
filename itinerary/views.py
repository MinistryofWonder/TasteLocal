"""
Itinerary views for TasteLocal platform.

Handles CRUD operations for food itineraries, drag-and-drop reordering,
public sharing, and quick-add from venue detail pages.
"""

import json
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.decorators import tourist_required
from venues.models import Venue
from .forms import AddToItineraryForm, ItineraryForm, ItineraryItemForm
from .models import Itinerary, ItineraryItem


@tourist_required
def itinerary_list(request):
    """Tourist's itinerary list grouped by date."""
    itineraries = Itinerary.objects.filter(
        tourist=request.user
    ).prefetch_related('items__venue__category')

    context = {'itineraries': itineraries}
    return render(request, 'itinerary/itinerary_list.html', context)


@tourist_required
def itinerary_create(request):
    """Create a new itinerary."""
    if request.method == 'POST':
        form = ItineraryForm(request.POST)
        if form.is_valid():
            itinerary = form.save(commit=False)
            itinerary.tourist = request.user
            itinerary.save()
            messages.success(request, f'Itinerary "{itinerary.title}" created!')
            return redirect('itinerary_detail', pk=itinerary.pk)
    else:
        form = ItineraryForm()

    return render(request, 'itinerary/itinerary_create.html', {'form': form})


@tourist_required
def itinerary_detail(request, pk):
    """View itinerary with ordered stops and mini-map."""
    itinerary = get_object_or_404(Itinerary, pk=pk, tourist=request.user)
    items = itinerary.items.select_related(
        'venue', 'venue__category'
    ).prefetch_related('venue__cuisine_types').order_by('order')

    # Build map markers JSON
    markers = []
    for item in items:
        v = item.venue
        markers.append({
            'name': v.name,
            'lat': float(v.latitude),
            'lng': float(v.longitude),
            'order': item.order,
            'category': v.category.name if v.category else '',
        })

    item_form = ItineraryItemForm()

    context = {
        'itinerary': itinerary,
        'items': items,
        'markers_json': json.dumps(markers),
        'item_form': item_form,
    }
    return render(request, 'itinerary/itinerary_detail.html', context)


@tourist_required
def itinerary_edit(request, pk):
    """Edit itinerary metadata."""
    itinerary = get_object_or_404(Itinerary, pk=pk, tourist=request.user)

    if request.method == 'POST':
        form = ItineraryForm(request.POST, instance=itinerary)
        if form.is_valid():
            form.save()
            messages.success(request, 'Itinerary updated!')
            return redirect('itinerary_detail', pk=itinerary.pk)
    else:
        form = ItineraryForm(instance=itinerary)

    return render(request, 'itinerary/itinerary_edit.html', {
        'form': form,
        'itinerary': itinerary,
    })


@tourist_required
@require_POST
def itinerary_delete(request, pk):
    """Delete an itinerary."""
    itinerary = get_object_or_404(Itinerary, pk=pk, tourist=request.user)
    title = itinerary.title
    itinerary.delete()
    messages.success(request, f'Itinerary "{title}" deleted.')
    return redirect('itinerary_list')


@tourist_required
@require_POST
def itinerary_add_venue(request, pk):
    """Add a venue to an itinerary."""
    itinerary = get_object_or_404(Itinerary, pk=pk, tourist=request.user)
    form = ItineraryItemForm(request.POST)

    if form.is_valid():
        item = form.save(commit=False)
        item.itinerary = itinerary
        # Set order to next available position
        max_order = itinerary.items.count()
        item.order = max_order + 1
        item.save()
        messages.success(request, f'Added {item.venue.name} to itinerary!')

    return redirect('itinerary_detail', pk=itinerary.pk)


@tourist_required
@require_POST
def itinerary_remove_item(request, pk, item_id):
    """Remove a stop from the itinerary."""
    itinerary = get_object_or_404(Itinerary, pk=pk, tourist=request.user)
    item = get_object_or_404(ItineraryItem, pk=item_id, itinerary=itinerary)
    venue_name = item.venue.name
    item.delete()

    # Re-order remaining items
    for i, remaining in enumerate(itinerary.items.order_by('order'), start=1):
        if remaining.order != i:
            remaining.order = i
            remaining.save(update_fields=['order'])

    messages.success(request, f'Removed {venue_name} from itinerary.')
    return redirect('itinerary_detail', pk=itinerary.pk)


@tourist_required
@require_POST
def itinerary_reorder(request, pk):
    """AJAX endpoint: update item order after drag-and-drop."""
    itinerary = get_object_or_404(Itinerary, pk=pk, tourist=request.user)

    try:
        data = json.loads(request.body)
        order_list = data.get('order', [])

        for new_order, item_id in enumerate(order_list, start=1):
            ItineraryItem.objects.filter(
                pk=item_id, itinerary=itinerary
            ).update(order=new_order)

        return JsonResponse({'status': 'ok'})
    except (json.JSONDecodeError, KeyError):
        return JsonResponse({'status': 'error'}, status=400)


def itinerary_public(request, pk):
    """Public shareable view of an itinerary (no login required)."""
    itinerary = get_object_or_404(Itinerary, pk=pk, is_public=True)
    items = itinerary.items.select_related(
        'venue', 'venue__category'
    ).prefetch_related('venue__cuisine_types').order_by('order')

    # Build map markers
    markers = []
    for item in items:
        v = item.venue
        markers.append({
            'name': v.name,
            'lat': float(v.latitude),
            'lng': float(v.longitude),
            'order': item.order,
            'category': v.category.name if v.category else '',
        })

    context = {
        'itinerary': itinerary,
        'items': items,
        'markers_json': json.dumps(markers),
    }
    return render(request, 'itinerary/itinerary_public.html', context)


@tourist_required
@require_POST
def add_to_itinerary(request, slug):
    """Quick-add a venue to an itinerary from the venue detail page."""
    venue = get_object_or_404(Venue, slug=slug, is_active=True)
    form = AddToItineraryForm(request.user, request.POST)

    if form.is_valid():
        itinerary = form.cleaned_data['itinerary']
        max_order = itinerary.items.count()
        ItineraryItem.objects.create(
            itinerary=itinerary,
            venue=venue,
            order=max_order + 1,
            planned_time=form.cleaned_data.get('planned_time'),
            notes=form.cleaned_data.get('notes', ''),
        )
        messages.success(
            request,
            f'Added {venue.name} to "{itinerary.title}"!'
        )
    else:
        messages.error(request, 'Could not add to itinerary.')

    return redirect('venue_detail', slug=slug)
