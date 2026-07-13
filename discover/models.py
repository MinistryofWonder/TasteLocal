"""
Discover models for TasteLocal platform.

Supports the 'Discover Something New' progressive food discovery engine
with cultural food stories and discovery levels (gateway → deeper → insider).
"""

from django.db import models


class FoodStory(models.Model):
    """
    Cultural food stories that provide context and encourage discovery.
    Each story is associated with a venue and/or a discovery level.

    Discovery Levels:
    - Gateway: Familiar foods tourists will recognise (Chicken Rice, Satay)
    - Deeper: More adventurous options (Laksa, Nasi Lemak, Chilli Crab)
    - Insider: Cultural immersion experiences (Rojak, Kway Chap, Durian)
    """
    DISCOVERY_LEVELS = [
        ('gateway', 'Gateway Food — Familiar Concepts'),
        ('deeper', 'Going Deeper — More Adventurous'),
        ('insider', 'Insider Experience — Cultural Immersion'),
    ]

    venue = models.ForeignKey(
        'venues.Venue',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='food_stories',
        help_text='The venue this story is associated with (optional).'
    )
    title = models.CharField(
        max_length=200,
        help_text='Story title (e.g., "The Journey of Hainanese Chicken Rice").'
    )
    content = models.TextField(
        help_text='Full story content — cultural context, history, significance.'
    )
    did_you_know = models.TextField(
        help_text='Short curiosity snippet for venue detail pages '
                  '(e.g., "Did you know Chicken Rice originated from Hainan province?").'
    )
    discovery_level = models.CharField(
        max_length=20,
        choices=DISCOVERY_LEVELS,
        help_text='Which discovery stage this food belongs to.'
    )
    cuisine_type = models.ForeignKey(
        'venues.CuisineType',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='food_stories',
        help_text='The cuisine type this story relates to.'
    )
    companion_suggestion = models.TextField(
        blank=True,
        help_text='Food pairing or companion dish suggestions.'
    )
    image = models.ImageField(
        upload_to='food_stories/',
        blank=True,
        null=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'food_stories'
        verbose_name = 'Food Story'
        verbose_name_plural = 'Food Stories'
        ordering = ['discovery_level', 'title']

    def __str__(self):
        return f"{self.title} ({self.get_discovery_level_display()})"
