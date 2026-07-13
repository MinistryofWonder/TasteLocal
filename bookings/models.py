"""
Booking models for TasteLocal platform.

Handles reservations for restaurants, food tours, and cooking classes.
Supports ISS-003: booking race condition prevention via status management.
"""

from django.conf import settings
from django.db import models


class Booking(models.Model):
    """
    A booking/reservation made by a tourist for a venue.
    Supports both instant confirmation and request-based booking flows.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending Confirmation'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
        ('no_show', 'No Show'),
    ]

    tourist = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bookings',
        help_text='The tourist who made the booking.'
    )
    venue = models.ForeignKey(
        'venues.Venue',
        on_delete=models.CASCADE,
        related_name='bookings',
        help_text='The venue being booked.'
    )
    booking_date = models.DateField(
        help_text='Date of the booking/visit.'
    )
    booking_time = models.TimeField(
        help_text='Time of the booking.'
    )
    party_size = models.IntegerField(
        default=1,
        help_text='Number of guests.'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    special_requests = models.TextField(
        blank=True,
        help_text='Any special requests from the tourist.'
    )
    dietary_notes = models.TextField(
        blank=True,
        help_text='Dietary requirements noted for this booking.'
    )
    vendor_notes = models.TextField(
        blank=True,
        help_text='Notes from the vendor about this booking.'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'bookings'
        verbose_name = 'Booking'
        verbose_name_plural = 'Bookings'
        ordering = ['-booking_date', '-booking_time']

    def __str__(self):
        return (
            f"Booking: {self.tourist.username} → {self.venue.name} "
            f"on {self.booking_date} at {self.booking_time}"
        )
