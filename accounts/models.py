"""
Account models for TasteLocal platform.

Defines custom User model with role-based access (tourist, vendor,
tourism_board, admin) and profile models for tourists and vendors.
"""

from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class User(AbstractUser):
    """
    Custom user model extending Django's AbstractUser.
    Adds role-based access control for the platform's four user types.
    """
    ROLE_CHOICES = [
        ('tourist', 'Tourist'),
        ('vendor', 'Vendor'),
        ('tourism_board', 'Tourism Board'),
        ('admin', 'Admin'),
    ]
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='tourist',
        help_text='User role determines dashboard access and permissions.'
    )
    profile_photo = models.ImageField(
        upload_to='profiles/',
        blank=True,
        null=True,
        help_text='Profile photo for the user.'
    )

    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    @property
    def is_tourist(self):
        return self.role == 'tourist'

    @property
    def is_vendor(self):
        return self.role == 'vendor'

    @property
    def is_tourism_board(self):
        return self.role == 'tourism_board'


class TouristProfile(models.Model):
    """
    Extended profile for tourist users.
    Stores experience profiling data, dietary preferences, currency preference,
    and trip details for the 'Discover Something New' recommendation engine.
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='tourist_profile'
    )

    # --- Demographics ---
    country_of_origin = models.CharField(
        max_length=100,
        help_text='Tourist\'s home country (for analytics).'
    )

    # --- Experience Profiling ---
    ADVENTURE_LEVELS = [
        ('adventurous', "I eat everything — surprise me!"),
        ('curious', "I'm cautious but curious"),
        ('conservative', "I stick to what I know"),
    ]
    adventure_level = models.CharField(
        max_length=20,
        choices=ADVENTURE_LEVELS,
        default='curious',
        help_text='How adventurous is the tourist with food?'
    )

    EXPERIENCE_TYPES = [
        ('street_food', 'Street food & markets'),
        ('casual', 'Casual dining'),
        ('fine_dining', 'Fine dining'),
        ('all', 'All of the above'),
    ]
    preferred_experience = models.CharField(
        max_length=20,
        choices=EXPERIENCE_TYPES,
        default='all',
        help_text='Preferred dining style.'
    )

    spice_tolerance = models.IntegerField(
        default=3,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text='Spice tolerance level: 1 (none) to 5 (maximum).'
    )
    texture_adventurous = models.BooleanField(
        default=False,
        help_text='Comfortable with unfamiliar textures? (e.g., durian, century egg)'
    )
    cultural_curiosity = models.BooleanField(
        default=True,
        help_text='Interested in food stories and cultural context?'
    )

    # --- Dietary Requirements ---
    # Many-to-many with DietaryTag (defined in venues app)
    dietary_requirements = models.ManyToManyField(
        'venues.DietaryTag',
        blank=True,
        related_name='tourists',
        help_text='Dietary requirements and restrictions.'
    )

    # --- Currency Preference ---
    preferred_currency = models.CharField(
        max_length=3,
        default='SGD',
        help_text='Preferred currency for price display (ISO 4217 code).'
    )

    # --- Trip Details ---
    trip_start_date = models.DateField(
        null=True,
        blank=True,
        help_text='Start date of trip to Singapore.'
    )
    trip_end_date = models.DateField(
        null=True,
        blank=True,
        help_text='End date of trip to Singapore.'
    )

    class Meta:
        db_table = 'tourist_profiles'
        verbose_name = 'Tourist Profile'
        verbose_name_plural = 'Tourist Profiles'

    def __str__(self):
        return f"Tourist Profile: {self.user.username}"

    @property
    def trip_duration_days(self):
        """Calculate trip duration from start and end dates."""
        if self.trip_start_date and self.trip_end_date:
            return (self.trip_end_date - self.trip_start_date).days + 1
        return None


class VendorProfile(models.Model):
    """
    Extended profile for vendor users.
    Stores business details and verification status.
    Vendors manage restaurant listings, food tours, and cooking classes.
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='vendor_profile'
    )
    business_name = models.CharField(
        max_length=200,
        help_text='Registered business name.'
    )
    business_registration = models.CharField(
        max_length=50,
        blank=True,
        help_text='Business registration number (optional).'
    )
    contact_phone = models.CharField(
        max_length=20,
        help_text='Business contact phone number.'
    )
    website = models.URLField(
        blank=True,
        help_text='Business website URL (optional).'
    )
    is_verified = models.BooleanField(
        default=False,
        help_text='Has the vendor been verified by admin?'
    )
    verification_date = models.DateTimeField(
        null=True,
        blank=True,
        help_text='Date when vendor was verified.'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'vendor_profiles'
        verbose_name = 'Vendor Profile'
        verbose_name_plural = 'Vendor Profiles'

    def __str__(self):
        return f"Vendor: {self.business_name} ({self.user.username})"
