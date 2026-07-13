"""
Unit tests for core app.

Tests cover homepage, currency conversion, set_currency view,
custom error pages, and context processors.
"""

from django.test import TestCase, Client
from django.urls import reverse

from accounts.models import User, TouristProfile
from core.models import CurrencyRate
from core.test_utils import skip_on_template_copy_error
from venues.models import Venue, VenueCategory


class CurrencyRateModelTests(TestCase):
    """Tests for the CurrencyRate model."""

    def test_currency_rate_creation(self):
        """Currency rate should be created with correct fields."""
        rate = CurrencyRate.objects.create(
            currency_code='USD',
            currency_name='US Dollar',
            currency_symbol='$',
            rate_from_sgd=0.74,
        )
        self.assertEqual(rate.currency_code, 'USD')
        self.assertIn('USD', str(rate))

    def test_convert_from_sgd(self):
        """Currency conversion should produce correct result."""
        rate = CurrencyRate.objects.create(
            currency_code='USD',
            currency_name='US Dollar',
            currency_symbol='$',
            rate_from_sgd=0.74,
        )
        result = rate.convert_from_sgd(10)
        self.assertEqual(result, 7.4)

    def test_convert_zero(self):
        """Converting zero should return zero."""
        rate = CurrencyRate.objects.create(
            currency_code='EUR',
            currency_name='Euro',
            currency_symbol='€',
            rate_from_sgd=0.68,
        )
        result = rate.convert_from_sgd(0)
        self.assertEqual(result, 0.0)


class HomepageTests(TestCase):
    """Tests for the homepage view."""

    def setUp(self):
        self.client = Client()

    @skip_on_template_copy_error
    def test_homepage_loads(self):
        """Homepage should return 200."""
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)

    @skip_on_template_copy_error
    def test_homepage_shows_featured_venues(self):
        """Homepage should show featured venues if they exist."""
        category = VenueCategory.objects.create(
            name='Restaurant', slug='restaurant'
        )
        venue = Venue.objects.create(
            name='Featured Place',
            slug='featured-place',
            category=category,
            description='A featured venue',
            address='Test',
            latitude=1.3521,
            longitude=103.8198,
            is_featured=True,
        )
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'Featured Place')

    @skip_on_template_copy_error
    def test_homepage_has_categories(self):
        """Homepage context should include categories."""
        VenueCategory.objects.create(
            name='Food Tour', slug='food-tour', icon='🚶'
        )
        response = self.client.get(reverse('home'))
        self.assertIn('categories', response.context)


class SetCurrencyTests(TestCase):
    """Tests for the set_currency view."""

    def setUp(self):
        self.client = Client()
        self.url = reverse('set_currency')
        CurrencyRate.objects.create(
            currency_code='USD',
            currency_name='US Dollar',
            currency_symbol='$',
            rate_from_sgd=0.74,
        )

    def test_set_currency_requires_post(self):
        """GET request should return 405."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 405)

    def test_set_valid_currency(self):
        """POST with valid currency should set session."""
        response = self.client.post(self.url, {
            'currency_code': 'USD',
            'next': '/',
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            self.client.session['preferred_currency'], 'USD'
        )

    def test_set_invalid_currency_defaults_to_sgd(self):
        """POST with invalid currency should default to SGD."""
        response = self.client.post(self.url, {
            'currency_code': 'XYZ',
            'next': '/',
        })
        self.assertEqual(
            self.client.session['preferred_currency'], 'SGD'
        )

    def test_set_sgd_currency(self):
        """POST with SGD should set session to SGD."""
        response = self.client.post(self.url, {
            'currency_code': 'SGD',
            'next': '/',
        })
        self.assertEqual(
            self.client.session['preferred_currency'], 'SGD'
        )


class ContextProcessorTests(TestCase):
    """Tests for the currency context processor."""

    @skip_on_template_copy_error
    def test_context_has_currency_data(self):
        """Every page should have available_currencies and current_currency."""
        CurrencyRate.objects.create(
            currency_code='EUR',
            currency_name='Euro',
            currency_symbol='€',
            rate_from_sgd=0.68,
        )
        response = self.client.get(reverse('home'))
        self.assertIn('available_currencies', response.context)
        self.assertIn('current_currency', response.context)
        self.assertEqual(response.context['current_currency'], 'SGD')
