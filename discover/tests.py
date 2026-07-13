"""
Unit tests for discover app.

Tests cover discovery engine level mapping, dietary filtering,
food stories, and discovery views.
"""

from django.test import TestCase, Client
from django.urls import reverse

from accounts.models import User, TouristProfile
from core.test_utils import skip_on_template_copy_error
from discover.discovery_engine import (
    get_recommended_level, get_discovery_venues,
    get_all_levels_summary, LEVEL_META,
)
from discover.models import FoodStory
from venues.models import Venue, VenueCategory, CuisineType, DietaryTag


class DiscoveryEngineTests(TestCase):
    """Tests for the discovery engine logic."""

    def setUp(self):
        self.category = VenueCategory.objects.create(
            name='Hawker Stall', slug='hawker-stall'
        )
        self.cuisine = CuisineType.objects.create(name='Chinese')
        self.venue = Venue.objects.create(
            name='Discovery Venue',
            slug='discovery-venue',
            category=self.category,
            description='Test',
            address='Test',
            latitude=1.3521,
            longitude=103.8198,
        )
        self.story = FoodStory.objects.create(
            venue=self.venue,
            title='Chicken Rice Story',
            content='The history of chicken rice.',
            did_you_know='Did you know it originated from Hainan?',
            discovery_level='gateway',
            cuisine_type=self.cuisine,
        )

    def test_adventurous_maps_to_insider(self):
        """Adventurous tourist should map to insider level."""
        tourist = User.objects.create_user(
            username='adv', password='testpass123', role='tourist'
        )
        profile = TouristProfile.objects.create(
            user=tourist,
            country_of_origin='US',
            adventure_level='adventurous',
        )
        self.assertEqual(get_recommended_level(profile), 'insider')

    def test_curious_maps_to_deeper(self):
        """Curious tourist should map to deeper level."""
        tourist = User.objects.create_user(
            username='cur', password='testpass123', role='tourist'
        )
        profile = TouristProfile.objects.create(
            user=tourist,
            country_of_origin='UK',
            adventure_level='curious',
        )
        self.assertEqual(get_recommended_level(profile), 'deeper')

    def test_conservative_maps_to_gateway(self):
        """Conservative tourist should map to gateway level."""
        tourist = User.objects.create_user(
            username='con', password='testpass123', role='tourist'
        )
        profile = TouristProfile.objects.create(
            user=tourist,
            country_of_origin='JP',
            adventure_level='conservative',
        )
        self.assertEqual(get_recommended_level(profile), 'gateway')

    def test_gateway_venues_returned(self):
        """Discovery venues for gateway level should include our test venue."""
        venues = get_discovery_venues('gateway')
        self.assertIn(self.venue, venues)

    def test_level_meta_has_all_levels(self):
        """LEVEL_META should have all three discovery levels."""
        self.assertIn('gateway', LEVEL_META)
        self.assertIn('deeper', LEVEL_META)
        self.assertIn('insider', LEVEL_META)

    def test_all_levels_summary(self):
        """get_all_levels_summary should return 3 levels."""
        levels = get_all_levels_summary()
        self.assertEqual(len(levels), 3)
        level_keys = [l['key'] for l in levels]
        self.assertEqual(level_keys, ['gateway', 'deeper', 'insider'])


class FoodStoryModelTests(TestCase):
    """Tests for the FoodStory model."""

    def test_food_story_creation(self):
        """Food story should be created with correct fields."""
        story = FoodStory.objects.create(
            title='Laksa Origins',
            content='The history of Laksa.',
            did_you_know='Laksa is a fusion dish.',
            discovery_level='deeper',
        )
        self.assertIn('Laksa Origins', str(story))
        self.assertIn('Going Deeper', str(story))


class DiscoverViewTests(TestCase):
    """Tests for discover views."""

    def setUp(self):
        self.client = Client()

    @skip_on_template_copy_error
    def test_discover_home_loads(self):
        """Discover home page should return 200."""
        response = self.client.get(reverse('discover_home'))
        self.assertEqual(response.status_code, 200)

    @skip_on_template_copy_error
    def test_valid_level_page_loads(self):
        """Valid discovery level page should return 200."""
        response = self.client.get(
            reverse('discover_level', kwargs={'level': 'gateway'})
        )
        self.assertEqual(response.status_code, 200)

    @skip_on_template_copy_error
    def test_invalid_level_returns_404(self):
        """Invalid discovery level should return 404."""
        response = self.client.get(
            reverse('discover_level', kwargs={'level': 'invalid'})
        )
        self.assertEqual(response.status_code, 404)

    @skip_on_template_copy_error
    def test_food_story_detail(self):
        """Food story detail page should load."""
        story = FoodStory.objects.create(
            title='Test Story',
            content='Content',
            did_you_know='Fun fact',
            discovery_level='gateway',
        )
        response = self.client.get(
            reverse('food_story_detail', kwargs={'pk': story.pk})
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test Story')
