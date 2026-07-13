"""
Itinerary models for TasteLocal platform.

Allows tourists to create multi-day food itineraries with ordered venue stops.
Supports public sharing for social advocacy.
"""

from django.conf import settings
from django.db import models


class Itinerary(models.Model):
    """
    A food itinerary created by a tourist.
    Can be made public for sharing with friends.
    """
    tourist = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='itineraries'
    )
    title = models.CharField(
        max_length=200,
        help_text='Name for this itinerary (e.g., "Day 1: Hawker Adventure").'
    )
    date = models.DateField(
        help_text='The date this itinerary is planned for.'
    )
    notes = models.TextField(
        blank=True,
        help_text='General notes about this itinerary.'
    )
    is_public = models.BooleanField(
        default=False,
        help_text='Make this itinerary shareable via public link.'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'itineraries'
        verbose_name = 'Itinerary'
        verbose_name_plural = 'Itineraries'
        ordering = ['date', '-created_at']

    def __str__(self):
        return f"{self.title} ({self.date}) — {self.tourist.username}"

    @property
    def total_stops(self):
        return self.items.count()


class ItineraryItem(models.Model):
    """
    A single stop/venue in an itinerary.
    Ordered by the 'order' field for drag-and-drop reordering.
    """
    itinerary = models.ForeignKey(
        Itinerary,
        on_delete=models.CASCADE,
        related_name='items'
    )
    venue = models.ForeignKey(
        'venues.Venue',
        on_delete=models.CASCADE,
        related_name='itinerary_items'
    )
    order = models.IntegerField(
        help_text='Display order within the itinerary (for drag-and-drop reordering).'
    )
    planned_time = models.TimeField(
        null=True,
        blank=True,
        help_text='Planned visit time.'
    )
    notes = models.TextField(
        blank=True,
        help_text='Notes about this stop (e.g., "Try the signature Laksa!").'
    )

    class Meta:
        db_table = 'itinerary_items'
        verbose_name = 'Itinerary Item'
        verbose_name_plural = 'Itinerary Items'
        ordering = ['order']
        unique_together = ['itinerary', 'order']

    def __str__(self):
        return f"Stop {self.order}: {self.venue.name} ({self.itinerary.title})"
