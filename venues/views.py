"""
Venue views for TasteLocal platform.

Handles search/filter, venue detail, vendor dashboard, and venue management.
"""

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Avg
from django.core.paginator import Paginator

from .models import (
    Venue, VenueCategory, CuisineType, DietaryTag,
    HawkerCentre, MenuItem, VenuePhoto,
)
from .forms import VenueForm, MenuItemForm, VenuePhotoForm
from reviews.models import Review
from accounts.decorators import vendor_required


# ============================================
# PUBLIC VIEWS
# ============================================

def venue_search(request):
    """
    Search and filter venues.
    Supports text query, category, cuisine, dietary, and price filters.
    """
    venues = Venue.objects.filter(is_active=True).select_related(
        'category'
    ).prefetch_related('cuisine_types', 'dietary_tags', 'photos')

    # --- Text Search ---
    query = request.GET.get('q', '').strip()
    if query:
        venues = venues.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(cuisine_types__name__icontains=query) |
            Q(address__icontains=query) |
            Q(menu_items__name__icontains=query)
        ).distinct()

    # --- Category Filter ---
    category_slug = request.GET.get('category', '')
    if category_slug:
        venues = venues.filter(category__slug=category_slug)

    # --- Cuisine Filter ---
    cuisine_id = request.GET.get('cuisine', '')
    if cuisine_id:
        venues = venues.filter(cuisine_types__id=cuisine_id)

    # --- Dietary Filter ---
    dietary_ids = request.GET.getlist('dietary')
    if dietary_ids:
        for d_id in dietary_ids:
            venues = venues.filter(dietary_tags__id=d_id)

    # --- Price Filter ---
    price = request.GET.get('price', '')
    if price:
        venues = venues.filter(price_range=price)

    # --- Sorting ---
    sort = request.GET.get('sort', 'rating')
    if sort == 'rating':
        venues = venues.order_by('-avg_rating', '-total_reviews')
    elif sort == 'price_low':
        venues = venues.order_by('price_range', '-avg_rating')
    elif sort == 'price_high':
        venues = venues.order_by('-price_range', '-avg_rating')
    elif sort == 'newest':
        venues = venues.order_by('-created_at')
    elif sort == 'reviews':
        venues = venues.order_by('-total_reviews', '-avg_rating')

    # --- Pagination ---
    paginator = Paginator(venues, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # --- Filter Options ---
    categories = VenueCategory.objects.all()
    cuisines = CuisineType.objects.all()
    dietary_tags = DietaryTag.objects.all()

    context = {
        'page_obj': page_obj,
        'query': query,
        'categories': categories,
        'cuisines': cuisines,
        'dietary_tags': dietary_tags,
        'selected_category': category_slug,
        'selected_cuisine': cuisine_id,
        'selected_dietary': dietary_ids,
        'selected_price': price,
        'selected_sort': sort,
        'total_results': paginator.count,
    }
    return render(request, 'venues/search_results.html', context)


def venue_detail(request, slug):
    """
    Venue detail page with full information, menu, photos, tips,
    reviews, and food stories.
    """
    venue = get_object_or_404(
        Venue.objects.select_related(
            'category', 'hawker_centre', 'vendor'
        ).prefetch_related(
            'cuisine_types', 'dietary_tags', 'photos',
            'menu_items', 'menu_items__dietary_tags',
            'practical_tips', 'food_stories',
        ),
        slug=slug, is_active=True
    )

    # Get reviews with related data
    reviews = Review.objects.filter(
        venue=venue
    ).select_related(
        'tourist'
    ).prefetch_related(
        'vendor_response'
    ).order_by('-created_at')[:10]

    # Signature dishes
    signature_items = venue.menu_items.filter(
        is_signature=True, is_available=True
    )
    regular_items = venue.menu_items.filter(
        is_signature=False, is_available=True
    )

    # Check if current user has already reviewed
    user_has_reviewed = False
    if request.user.is_authenticated:
        user_has_reviewed = Review.objects.filter(
            venue=venue, tourist=request.user
        ).exists()

    context = {
        'venue': venue,
        'reviews': reviews,
        'signature_items': signature_items,
        'regular_items': regular_items,
        'user_has_reviewed': user_has_reviewed,
    }
    return render(request, 'venues/venue_detail.html', context)


def hawker_centre_detail(request, pk):
    """Hawker centre detail with all its stalls."""
    centre = get_object_or_404(HawkerCentre, pk=pk)
    stalls = Venue.objects.filter(
        hawker_centre=centre, is_active=True
    ).select_related('category').prefetch_related(
        'cuisine_types', 'dietary_tags', 'photos'
    ).order_by('-avg_rating')

    context = {
        'centre': centre,
        'stalls': stalls,
    }
    return render(request, 'venues/hawker_centre_detail.html', context)


def map_view(request):
    """Interactive map page showing all active venues."""
    venues = Venue.objects.filter(
        is_active=True
    ).select_related('category').values(
        'name', 'slug', 'latitude', 'longitude',
        'price_range', 'avg_rating', 'category__name', 'category__icon',
        'address',
    )
    hawker_centres = HawkerCentre.objects.values(
        'name', 'latitude', 'longitude', 'nearest_mrt', 'total_stalls',
    )

    import json
    context = {
        'venues_json': json.dumps(list(venues), default=str),
        'hawker_centres_json': json.dumps(list(hawker_centres), default=str),
    }
    return render(request, 'venues/map.html', context)


# ============================================
# VENDOR VIEWS
# ============================================

@vendor_required
def vendor_dashboard(request):
    """Vendor dashboard showing their venues, bookings, and reviews."""
    try:
        vendor_profile = request.user.vendor_profile
    except Exception:
        messages.error(request, 'Vendor profile not found.')
        return redirect('home')

    venues = Venue.objects.filter(
        vendor=vendor_profile
    ).prefetch_related('photos', 'bookings')

    # Recent bookings across all vendor venues
    from bookings.models import Booking
    recent_bookings = Booking.objects.filter(
        venue__vendor=vendor_profile
    ).select_related('tourist', 'venue').order_by('-created_at')[:10]

    # Recent reviews across all vendor venues
    recent_reviews = Review.objects.filter(
        venue__vendor=vendor_profile
    ).select_related('tourist', 'venue').order_by('-created_at')[:5]

    context = {
        'vendor_profile': vendor_profile,
        'venues': venues,
        'recent_bookings': recent_bookings,
        'recent_reviews': recent_reviews,
    }
    return render(request, 'venues/vendor_dashboard.html', context)


@vendor_required
def venue_create(request):
    """Create a new venue listing."""
    try:
        vendor_profile = request.user.vendor_profile
    except Exception:
        messages.error(request, 'Vendor profile not found.')
        return redirect('home')

    if not vendor_profile.is_verified:
        messages.warning(
            request,
            'Your vendor account must be verified before you can add venues. '
            'Please contact our team.'
        )
        return redirect('vendor_dashboard')

    if request.method == 'POST':
        form = VenueForm(request.POST)
        if form.is_valid():
            venue = form.save(commit=False)
            venue.vendor = vendor_profile
            venue.is_curated = False
            venue.save()
            form.save_m2m()
            messages.success(request, f'"{venue.name}" has been created!')
            return redirect('venue_manage', slug=venue.slug)
    else:
        form = VenueForm()

    return render(request, 'venues/venue_form.html', {
        'form': form,
        'is_edit': False,
    })


@vendor_required
def venue_edit(request, slug):
    """Edit an existing venue listing."""
    venue = get_object_or_404(Venue, slug=slug)

    # Ensure vendor owns this venue
    try:
        if venue.vendor != request.user.vendor_profile:
            messages.error(request, 'You do not own this venue.')
            return redirect('vendor_dashboard')
    except Exception:
        messages.error(request, 'Access denied.')
        return redirect('vendor_dashboard')

    if request.method == 'POST':
        form = VenueForm(request.POST, instance=venue)
        if form.is_valid():
            form.save()
            messages.success(request, f'"{venue.name}" has been updated!')
            return redirect('venue_manage', slug=venue.slug)
    else:
        form = VenueForm(instance=venue)

    return render(request, 'venues/venue_form.html', {
        'form': form,
        'venue': venue,
        'is_edit': True,
    })


@vendor_required
def venue_manage(request, slug):
    """Manage a venue — menu items, photos, bookings."""
    venue = get_object_or_404(Venue, slug=slug)

    try:
        if venue.vendor != request.user.vendor_profile:
            messages.error(request, 'You do not own this venue.')
            return redirect('vendor_dashboard')
    except Exception:
        messages.error(request, 'Access denied.')
        return redirect('vendor_dashboard')

    menu_items = venue.menu_items.all()
    photos = venue.photos.all()

    from bookings.models import Booking
    bookings = Booking.objects.filter(
        venue=venue
    ).select_related('tourist').order_by('-booking_date')[:20]

    reviews = Review.objects.filter(
        venue=venue
    ).select_related('tourist').order_by('-created_at')[:10]

    context = {
        'venue': venue,
        'menu_items': menu_items,
        'photos': photos,
        'bookings': bookings,
        'reviews': reviews,
        'menu_form': MenuItemForm(),
        'photo_form': VenuePhotoForm(),
    }
    return render(request, 'venues/venue_manage.html', context)


@vendor_required
def menu_item_add(request, slug):
    """Add a menu item to a venue."""
    venue = get_object_or_404(Venue, slug=slug)

    try:
        if venue.vendor != request.user.vendor_profile:
            messages.error(request, 'Access denied.')
            return redirect('vendor_dashboard')
    except Exception:
        return redirect('vendor_dashboard')

    if request.method == 'POST':
        form = MenuItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save(commit=False)
            item.venue = venue
            item.save()
            form.save_m2m()
            messages.success(request, f'"{item.name}" added to menu!')
    return redirect('venue_manage', slug=slug)


@vendor_required
def menu_item_delete(request, slug, item_id):
    """Delete a menu item."""
    venue = get_object_or_404(Venue, slug=slug)
    try:
        if venue.vendor != request.user.vendor_profile:
            messages.error(request, 'Access denied.')
            return redirect('vendor_dashboard')
    except Exception:
        return redirect('vendor_dashboard')

    item = get_object_or_404(MenuItem, pk=item_id, venue=venue)
    if request.method == 'POST':
        item.delete()
        messages.success(request, 'Menu item deleted.')
    return redirect('venue_manage', slug=slug)


@vendor_required
def venue_photo_add(request, slug):
    """Upload a photo for a venue."""
    venue = get_object_or_404(Venue, slug=slug)
    try:
        if venue.vendor != request.user.vendor_profile:
            messages.error(request, 'Access denied.')
            return redirect('vendor_dashboard')
    except Exception:
        return redirect('vendor_dashboard')

    if request.method == 'POST':
        form = VenuePhotoForm(request.POST, request.FILES)
        if form.is_valid():
            photo = form.save(commit=False)
            photo.venue = venue
            photo.save()
            messages.success(request, 'Photo uploaded!')
    return redirect('venue_manage', slug=slug)
