"""Admin configuration for venues app."""

from django.contrib import admin
from .models import (
    VenueCategory, CuisineType, DietaryTag, HawkerCentre,
    Venue, MenuItem, VenuePhoto, PracticalTip
)


@admin.register(VenueCategory)
class VenueCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon', 'slug')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(CuisineType)
class CuisineTypeAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(DietaryTag)
class DietaryTagAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon', 'is_certification')
    list_filter = ('is_certification',)


@admin.register(HawkerCentre)
class HawkerCentreAdmin(admin.ModelAdmin):
    list_display = ('name', 'nearest_mrt', 'total_stalls',
                    'has_aircon_section')
    search_fields = ('name', 'address')


class MenuItemInline(admin.TabularInline):
    """Inline menu items on the Venue admin page."""
    model = MenuItem
    extra = 1
    fields = ('name', 'price_sgd', 'is_signature', 'spice_level', 'is_available')


class VenuePhotoInline(admin.TabularInline):
    """Inline photos on the Venue admin page."""
    model = VenuePhoto
    extra = 1
    fields = ('image', 'caption', 'is_primary')


class PracticalTipInline(admin.TabularInline):
    """Inline practical tips on the Venue admin page."""
    model = PracticalTip
    extra = 1
    fields = ('tip_type', 'content')


@admin.register(Venue)
class VenueAdmin(admin.ModelAdmin):
    """
    Full-featured venue admin with inline photos, menu items, and tips.
    Supports filtering by curated vs vendor-managed.
    """
    list_display = ('name', 'category', 'price_range', 'is_curated',
                    'is_featured', 'avg_rating', 'total_reviews', 'is_active')
    list_filter = ('category', 'is_curated', 'is_featured', 'is_active',
                   'price_range')
    search_fields = ('name', 'description', 'address')
    prepopulated_fields = {'slug': ('name',)}
    filter_horizontal = ('cuisine_types', 'dietary_tags')
    inlines = [MenuItemInline, VenuePhotoInline, PracticalTipInline]

    fieldsets = (
        ('Basic Info', {
            'fields': ('name', 'slug', 'category', 'cuisine_types',
                       'description')
        }),
        ('Location', {
            'fields': ('address', 'latitude', 'longitude', 'nearest_mrt')
        }),
        ('Hawker Info', {
            'fields': ('hawker_centre', 'stall_number'),
            'classes': ('collapse',),
        }),
        ('Ownership', {
            'fields': ('vendor', 'is_curated')
        }),
        ('Pricing & Dietary', {
            'fields': ('price_range', 'dietary_tags')
        }),
        ('Practical Info', {
            'fields': ('opening_hours', 'accepts_credit_card',
                       'accepts_paynow', 'cash_only',
                       'accepts_reservations',
                       'avg_queue_time_peak', 'avg_queue_time_offpeak',
                       'best_visit_time', 'ordering_tips')
        }),
        ('Tour/Class Info', {
            'fields': ('duration_minutes', 'max_group_size'),
            'classes': ('collapse',),
        }),
        ('Status', {
            'fields': ('is_active', 'is_featured', 'avg_rating',
                       'total_reviews')
        }),
    )


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'venue', 'price_sgd', 'is_signature',
                    'spice_level', 'is_available')
    list_filter = ('is_signature', 'is_available', 'spice_level')
    search_fields = ('name', 'venue__name')
