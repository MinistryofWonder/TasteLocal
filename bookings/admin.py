"""Admin configuration for bookings app."""

from django.contrib import admin
from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('tourist', 'venue', 'booking_date', 'booking_time',
                    'party_size', 'status', 'created_at')
    list_filter = ('status', 'booking_date')
    search_fields = ('tourist__username', 'venue__name')
    date_hierarchy = 'booking_date'
