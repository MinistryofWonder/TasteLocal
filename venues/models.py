"""
Venue models for TasteLocal platform.

Defines the complete venue listing system including categories, cuisine types,
dietary tags, hawker centres, venues, menu items, photos, and practical tips.
Supports the dual venue model: curated hawker stalls vs vendor-managed restaurants.
"""

from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.utils.text import slugify


class VenueCategory(models.Model):
    """
    Top-level venue classification.
    Categories: Restaurant, Hawker Stall, Food Tour, Cooking Class.
    """
    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(
        max_length=10,
        blank=True,
        help_text='Emoji icon for the category (e.g., 🍜, 🏪).'
    )

    class Meta:
        db_table = 'venue_categories'
        verbose_name = 'Venue Category'
        verbose_name_plural = 'Venue Categories'
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class CuisineType(models.Model):
    """
    Cuisine classification for venues and menu items.
    Examples: Chinese, Malay, Indian, Peranakan, Japanese, Western, etc.
    """
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        db_table = 'cuisine_types'
        verbose_name = 'Cuisine Type'
        verbose_name_plural = 'Cuisine Types'
        ordering = ['name']

    def __str__(self):
        return self.name


class DietaryTag(models.Model):
    """
    Dietary requirement tags for venues and menu items.
    Examples: Halal Certified, Muslim-Friendly, Vegetarian, Vegan, Gluten-Free.

    Distinguishes between formal certifications (is_certification=True)
    and general dietary labels (is_certification=False).
    This supports ISS-002: Halal vs Muslim-Friendly distinction.
    """
    name = models.CharField(max_length=50, unique=True)
    icon = models.CharField(
        max_length=10,
        blank=True,
        help_text='Emoji or icon for the tag.'
    )
    description = models.TextField(
        blank=True,
        help_text='Explanation of what this dietary tag means.'
    )
    is_certification = models.BooleanField(
        default=False,
        help_text='True for formal certifications (e.g., MUIS Halal Certified). '
                  'False for general labels (e.g., Vegetarian, Muslim-Friendly).'
    )

    class Meta:
        db_table = 'dietary_tags'
        verbose_name = 'Dietary Tag'
        verbose_name_plural = 'Dietary Tags'
        ordering = ['name']

    def __str__(self):
        cert = " ✓" if self.is_certification else ""
        return f"{self.name}{cert}"


class HawkerCentre(models.Model):
    """
    Hawker centre locations that group multiple hawker stalls.
    Contains practical visiting tips for tourists.
    """
    name = models.CharField(max_length=200)
    address = models.TextField()
    latitude = models.DecimalField(
        max_digits=10, decimal_places=7,
        help_text='GPS latitude for map display.'
    )
    longitude = models.DecimalField(
        max_digits=10, decimal_places=7,
        help_text='GPS longitude for map display.'
    )
    nearest_mrt = models.CharField(
        max_length=100,
        help_text='Nearest MRT station name.'
    )
    has_aircon_section = models.BooleanField(
        default=False,
        help_text='Does the centre have an air-conditioned section?'
    )
    has_toilets = models.BooleanField(default=True)
    has_wifi = models.BooleanField(default=False)
    nearest_atm = models.CharField(max_length=200, blank=True)
    total_stalls = models.IntegerField(default=0)
    opening_hours = models.TextField(
        help_text='General opening hours for the centre.'
    )
    description = models.TextField()
    hawker_tips = models.TextField(
        blank=True,
        help_text='Cultural tips for tourists visiting this hawker centre.'
    )
    image = models.ImageField(
        upload_to='hawker_centres/',
        blank=True,
        null=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'hawker_centres'
        verbose_name = 'Hawker Centre'
        verbose_name_plural = 'Hawker Centres'
        ordering = ['name']

    def __str__(self):
        return self.name


class Venue(models.Model):
    """
    Core venue model representing all food venue types.

    Supports two ownership models:
    - Vendor-managed (vendor is set, is_curated=False): restaurants, food tours, cooking classes
    - Curated (vendor is NULL, is_curated=True): hawker stalls managed by admin/editorial team
    """
    # --- Core Fields ---
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    category = models.ForeignKey(
        VenueCategory,
        on_delete=models.PROTECT,
        related_name='venues'
    )
    cuisine_types = models.ManyToManyField(
        CuisineType,
        related_name='venues',
        help_text='Cuisine types served at this venue.'
    )
    description = models.TextField()

    # --- Location ---
    address = models.TextField()
    latitude = models.DecimalField(
        max_digits=10, decimal_places=7,
        help_text='GPS latitude for map display.'
    )
    longitude = models.DecimalField(
        max_digits=10, decimal_places=7,
        help_text='GPS longitude for map display.'
    )
    nearest_mrt = models.CharField(max_length=100, blank=True)

    # --- Hawker-Specific ---
    hawker_centre = models.ForeignKey(
        HawkerCentre,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='stalls',
        help_text='The hawker centre this stall belongs to (NULL for restaurants).'
    )
    stall_number = models.CharField(
        max_length=20,
        blank=True,
        help_text='Stall number within the hawker centre (e.g., "#01-23").'
    )

    # --- Ownership ---
    vendor = models.ForeignKey(
        'accounts.VendorProfile',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='venues',
        help_text='The vendor who manages this listing (NULL for curated hawker stalls).'
    )
    is_curated = models.BooleanField(
        default=False,
        help_text='True for hawker stalls managed by TasteLocal editorial team.'
    )

    # --- Pricing ---
    PRICE_RANGES = [
        ('$', '$3-8'),
        ('$$', '$8-20'),
        ('$$$', '$20-50'),
        ('$$$$', '$50+'),
    ]
    price_range = models.CharField(
        max_length=5,
        choices=PRICE_RANGES,
        default='$$'
    )

    # --- Dietary ---
    dietary_tags = models.ManyToManyField(
        DietaryTag,
        blank=True,
        related_name='venues',
        help_text='Dietary certifications and labels for this venue.'
    )

    # --- Practical Info ---
    opening_hours = models.TextField(
        blank=True,
        help_text='Operating hours.'
    )
    accepts_credit_card = models.BooleanField(default=False)
    accepts_paynow = models.BooleanField(default=False)
    cash_only = models.BooleanField(default=False)
    accepts_reservations = models.BooleanField(
        default=False,
        help_text='Can tourists book/reserve at this venue?'
    )
    avg_queue_time_peak = models.IntegerField(
        default=0,
        help_text='Average queue time in minutes during peak hours.'
    )
    avg_queue_time_offpeak = models.IntegerField(
        default=0,
        help_text='Average queue time in minutes during off-peak hours.'
    )
    best_visit_time = models.CharField(
        max_length=200,
        blank=True,
        help_text='Recommended time to visit (e.g., "Weekday lunchtimes, before 11:30am").'
    )
    ordering_tips = models.TextField(
        blank=True,
        help_text='Tips for ordering at this venue.'
    )

    # --- Tour/Class-Specific ---
    duration_minutes = models.IntegerField(
        null=True,
        blank=True,
        help_text='Duration in minutes (for food tours and cooking classes).'
    )
    max_group_size = models.IntegerField(
        null=True,
        blank=True,
        help_text='Maximum group size (for food tours and cooking classes).'
    )

    # --- Status ---
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(
        default=False,
        help_text='Featured on the homepage.'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # --- Denormalized Rating (for performance — ISS-001) ---
    avg_rating = models.DecimalField(
        max_digits=3, decimal_places=2, default=0.00,
        help_text='Average rating (denormalized from reviews for query performance).'
    )
    total_reviews = models.IntegerField(
        default=0,
        help_text='Total review count (denormalized).'
    )

    class Meta:
        db_table = 'venues'
        verbose_name = 'Venue'
        verbose_name_plural = 'Venues'
        ordering = ['-is_featured', '-avg_rating']

    def __str__(self):
        return f"{self.name} ({self.category.name})"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class MenuItem(models.Model):
    """
    Individual menu items for a venue.
    Includes price, spice level, and dietary tags for filtering.
    """
    venue = models.ForeignKey(
        Venue,
        on_delete=models.CASCADE,
        related_name='menu_items'
    )
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price_sgd = models.DecimalField(
        max_digits=8, decimal_places=2,
        help_text='Price in SGD.'
    )
    is_signature = models.BooleanField(
        default=False,
        help_text='Is this a signature/must-try dish?'
    )
    spice_level = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        help_text='Spice level: 0 (none) to 5 (extremely spicy).'
    )
    dietary_tags = models.ManyToManyField(
        DietaryTag,
        blank=True,
        related_name='menu_items'
    )
    image = models.ImageField(
        upload_to='menu_items/',
        blank=True,
        null=True
    )
    is_available = models.BooleanField(default=True)

    class Meta:
        db_table = 'menu_items'
        verbose_name = 'Menu Item'
        verbose_name_plural = 'Menu Items'
        ordering = ['-is_signature', 'name']

    def __str__(self):
        return f"{self.name} - ${self.price_sgd} ({self.venue.name})"


class VenuePhoto(models.Model):
    """Photos for a venue listing."""
    venue = models.ForeignKey(
        Venue,
        on_delete=models.CASCADE,
        related_name='photos'
    )
    image = models.ImageField(upload_to='venues/')
    caption = models.CharField(max_length=200, blank=True)
    is_primary = models.BooleanField(
        default=False,
        help_text='Primary photo shown in search results and cards.'
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'venue_photos'
        verbose_name = 'Venue Photo'
        verbose_name_plural = 'Venue Photos'
        ordering = ['-is_primary', '-uploaded_at']

    def __str__(self):
        return f"Photo: {self.venue.name} - {self.caption or 'No caption'}"


class PracticalTip(models.Model):
    """
    Practical tips for tourists visiting a venue.
    Covers ordering, payment, queue, etiquette, etc.
    """
    TIP_TYPES = [
        ('ordering', 'Ordering Tips'),
        ('payment', 'Payment Info'),
        ('queue', 'Queue & Timing'),
        ('etiquette', 'Cultural Etiquette'),
        ('accessibility', 'Accessibility'),
        ('general', 'General Tips'),
    ]
    venue = models.ForeignKey(
        Venue,
        on_delete=models.CASCADE,
        related_name='practical_tips'
    )
    tip_type = models.CharField(max_length=20, choices=TIP_TYPES)
    content = models.TextField()

    class Meta:
        db_table = 'practical_tips'
        verbose_name = 'Practical Tip'
        verbose_name_plural = 'Practical Tips'

    def __str__(self):
        return f"{self.get_tip_type_display()}: {self.venue.name}"
