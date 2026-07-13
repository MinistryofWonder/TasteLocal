"""
Unit tests for itinerary app.

Tests cover itinerary CRUD, add/remove items, reorder,
public sharing, and access control.
"""

import json
from datetime import date, timedelta

from django.test import TestCase, Client
from django.urls import reverse

from accounts.models import User, TouristProfile
from core.test_utils import skip_on_template_copy_error
from itinerary.models import Itinerary, ItineraryItem
from venues.models import Venue, VenueCategory


class ItineraryModelTests(TestCase):
    """Tests for the Itinerary model."""

    def setUp(self):
        self.tourist = User.objects.create_user(
            username='itintourist', password='testpass123', role='tourist'
        )

    def test_itinerary_creation(self):
        """Itinerary should be created with correct fields."""
        itinerary = Itinerary.objects.create(
            tourist=self.tourist,
            title='Day 1: Hawker Tour',
            date=date.today() + timedelta(days=1),
        )
        self.assertEqual(itinerary.title, 'Day 1: Hawker Tour')
        self.assertFalse(itinerary.is_public)
        self.assertEqual(itinerary.total_stops, 0)

    def test_itinerary_str(self):
        """String includes title, date, and tourist name."""
        itinerary = Itinerary.objects.create(
            tourist=self.tourist,
            title='Test Itinerary',
            date=date.today(),
        )
        self.assertIn('Test Itinerary', str(itinerary))


class ItineraryViewTests(TestCase):
    """Tests for itinerary views."""

    def setUp(self):
        self.client = Client()
        self.tourist = User.objects.create_user(
            username='itvtourist', password='testpass123', role='tourist'
        )
        TouristProfile.objects.create(
            user=self.tourist, country_of_origin='US'
        )
        self.category = VenueCategory.objects.create(
            name='Restaurant', slug='restaurant'
        )
        self.venue = Venue.objects.create(
            name='Itinerary Venue',
            slug='itinerary-venue',
            category=self.category,
            description='Test',
            address='Test',
            latitude=1.3521,
            longitude=103.8198,
        )

    def test_itinerary_list_requires_tourist(self):
        """Itinerary list requires tourist login."""
        response = self.client.get(reverse('itinerary_list'))
        self.assertEqual(response.status_code, 302)

    @skip_on_template_copy_error
    def test_tourist_can_view_list(self):
        """Tourist should see their itinerary list."""
        self.client.login(username='itvtourist', password='testpass123')
        response = self.client.get(reverse('itinerary_list'))
        self.assertEqual(response.status_code, 200)

    def test_create_itinerary(self):
        """Tourist should be able to create an itinerary."""
        self.client.login(username='itvtourist', password='testpass123')
        response = self.client.post(reverse('itinerary_create'), {
            'title': 'New Itinerary',
            'date': (date.today() + timedelta(days=1)).isoformat(),
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Itinerary.objects.filter(title='New Itinerary').exists())

    def test_delete_itinerary(self):
        """Tourist should be able to delete their itinerary."""
        self.client.login(username='itvtourist', password='testpass123')
        itinerary = Itinerary.objects.create(
            tourist=self.tourist,
            title='To Delete',
            date=date.today(),
        )
        response = self.client.post(
            reverse('itinerary_delete', kwargs={'pk': itinerary.pk})
        )
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Itinerary.objects.filter(pk=itinerary.pk).exists())

    @skip_on_template_copy_error
    def test_public_itinerary_accessible(self):
        """Public itinerary should be accessible without login."""
        itinerary = Itinerary.objects.create(
            tourist=self.tourist,
            title='Public Tour',
            date=date.today(),
            is_public=True,
        )
        response = self.client.get(
            reverse('itinerary_public', kwargs={'pk': itinerary.pk})
        )
        self.assertEqual(response.status_code, 200)

    @skip_on_template_copy_error
    def test_private_itinerary_not_publicly_accessible(self):
        """Private itinerary should return 404 on public URL."""
        itinerary = Itinerary.objects.create(
            tourist=self.tourist,
            title='Private Tour',
            date=date.today(),
            is_public=False,
        )
        response = self.client.get(
            reverse('itinerary_public', kwargs={'pk': itinerary.pk})
        )
        self.assertEqual(response.status_code, 404)

    def test_add_venue_to_itinerary(self):
        """Tourist should be able to add a venue to their itinerary."""
        self.client.login(username='itvtourist', password='testpass123')
        itinerary = Itinerary.objects.create(
            tourist=self.tourist,
            title='Add Test',
            date=date.today(),
        )
        response = self.client.post(
            reverse('itinerary_add_venue', kwargs={'pk': itinerary.pk}),
            {'venue': self.venue.pk}
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(itinerary.items.count(), 1)

    def test_vendor_cannot_access_itinerary(self):
        """Vendor should be redirected from itinerary pages."""
        vendor = User.objects.create_user(
            username='itvendor', password='testpass123', role='vendor'
        )
        self.client.login(username='itvendor', password='testpass123')
        response = self.client.get(reverse('itinerary_list'))
        self.assertEqual(response.status_code, 302)
