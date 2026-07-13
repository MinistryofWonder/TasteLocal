"""
Review models for TasteLocal platform.

Handles tourist reviews with star ratings, photos, and vendor responses.
"""

from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class Review(models.Model):
    """
    A review left by a tourist for a venue they visited.
    Includes star rating, text content, optional photo, and visit date.
    """
    venue = models.ForeignKey(
        'venues.Venue',
        on_delete=models.CASCADE,
        related_name='reviews'
    )
    tourist = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reviews'
    )
    rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text='Rating from 1 (poor) to 5 (excellent).'
    )
    title = models.CharField(
        max_length=200,
        help_text='Brief review title.'
    )
    content = models.TextField(
        help_text='Detailed review content.'
    )
    visit_date = models.DateField(
        help_text='Date the tourist visited the venue.'
    )
    photo = models.ImageField(
        upload_to='reviews/',
        blank=True,
        null=True,
        help_text='Optional photo from the visit.'
    )
    is_verified = models.BooleanField(
        default=False,
        help_text='Verified review (tourist has a confirmed booking).'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'reviews'
        verbose_name = 'Review'
        verbose_name_plural = 'Reviews'
        ordering = ['-created_at']
        # Prevent duplicate reviews from same tourist for same venue
        unique_together = ['venue', 'tourist']

    def __str__(self):
        return f"Review: {self.tourist.username} → {self.venue.name} ({self.rating}★)"


class VendorResponse(models.Model):
    """
    A vendor's response to a tourist review.
    Each review can have at most one vendor response (OneToOne).
    """
    review = models.OneToOneField(
        Review,
        on_delete=models.CASCADE,
        related_name='vendor_response'
    )
    vendor = models.ForeignKey(
        'accounts.VendorProfile',
        on_delete=models.CASCADE,
        related_name='review_responses'
    )
    content = models.TextField(
        help_text='Vendor response to the review.'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'vendor_responses'
        verbose_name = 'Vendor Response'
        verbose_name_plural = 'Vendor Responses'

    def __str__(self):
        return f"Response to: {self.review}"
