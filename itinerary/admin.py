"""Admin configuration for itinerary app."""

from django.contrib import admin
from .models import Itinerary, ItineraryItem


class ItineraryItemInline(admin.TabularInline):
    model = ItineraryItem
    extra = 1
    fields = ('order', 'venue', 'planned_time', 'notes')


@admin.register(Itinerary)
class ItineraryAdmin(admin.ModelAdmin):
    list_display = ('title', 'tourist', 'date', 'is_public', 'total_stops')
    list_filter = ('is_public', 'date')
    search_fields = ('title', 'tourist__username')
    inlines = [ItineraryItemInline]

    def total_stops(self, obj):
        return obj.items.count()
    total_stops.short_description = 'Stops'
