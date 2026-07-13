"""
Unit tests for bookings app.

Tests cover booking creation, cancellation, vendor management actions,
past date validation, and access control.
"""

from datetime import date, timedelta

from django.test import TestCase, Client
from django.urls import reverse

from accounts.models import User, VendorProfile, TouristProfile
from bookings.forms import BookingForm
from bookings.models import Booking
from core.test_utils import skip_on_template_copy_error
from venues.models import Venue, VenueCategory


class BookingFormTests(TestCase):
    """Tests for the BookingForm."""

    def test_valid_future_date(self):
        """Booking with future date should be valid."""
        form = BookingForm(data={
            'booking_date': date.today() + timedelta(days=1),
            'booking_time': '12:00',
            'party_size': 2,
        })
        self.assertTrue(form.is_valid())

    def test_today_date_is_valid(self):
        """Booking for today should be valid."""
        form = BookingForm(data={
            'booking_date': date.today(),
            'booking_time': '12:00',
            'party_size': 2,
        })
        self.assertTrue(form.is_valid())

    def test_past_date_rejected(self):
        """Booking with past date should be rejected."""
        form = BookingForm(data={
            'booking_date': date.today() - timedelta(days=1),
            'booking_time': '12:00',
            'party_size': 2,
        })
        self.assertFalse(form.is_valid())
        self.assertIn('booking_date', form.errors)


class BookingModelTests(TestCase):
    """Tests for the Booking model."""

    def setUp(self):
        self.category = VenueCategory.objects.create(
            name='Restaurant', slug='restaurant'
        )
        self.venue = Venue.objects.create(
            name='Book Test Venue',
            slug='book-test-venue',
            category=self.category,
            description='Test',
            address='Test',
            latitude=1.3521,
            longitude=103.8198,
            accepts_reservations=True,
        )
        self.tourist = User.objects.create_user(
            username='booktourist', password='testpass123', role='tourist'
        )
        TouristProfile.objects.create(
            user=self.tourist, country_of_origin='UK'
        )

    def test_booking_creation(self):
        """Booking should be created with default pending status."""
        booking = Booking.objects.create(
            tourist=self.tourist,
            venue=self.venue,
            booking_date=date.today() + timedelta(days=1),
            booking_time='12:00',
            party_size=2,
        )
        self.assertEqual(booking.status, 'pending')

    def test_booking_str(self):
        """Booking string includes tourist, venue, date."""
        booking = Booking.objects.create(
            tourist=self.tourist,
            venue=self.venue,
            booking_date=date.today() + timedelta(days=1),
            booking_time='12:00',
            party_size=2,
        )
        self.assertIn('booktourist', str(booking))
        self.assertIn('Book Test Venue', str(booking))


class BookingViewTests(TestCase):
    """Tests for booking views."""

    def setUp(self):
        self.client = Client()
        self.category = VenueCategory.objects.create(
            name='Restaurant', slug='restaurant'
        )
        self.venue = Venue.objects.create(
            name='Bookable Venue',
            slug='bookable-venue',
            category=self.category,
            description='Test',
            address='Test',
            latitude=1.3521,
            longitude=103.8198,
            accepts_reservations=True,
        )
        self.tourist = User.objects.create_user(
            username='viewtourist', password='testpass123', role='tourist'
        )
        TouristProfile.objects.create(
            user=self.tourist, country_of_origin='US'
        )

    def test_booking_create_requires_tourist(self):
        """Vendor should not be able to create bookings."""
        vendor = User.objects.create_user(
            username='vendorbooker', password='testpass123', role='vendor'
        )
        self.client.login(username='vendorbooker', password='testpass123')
        response = self.client.get(
            reverse('booking_create', kwargs={'slug': 'bookable-venue'})
        )
        self.assertEqual(response.status_code, 302)  # Redirect away

    @skip_on_template_copy_error
    def test_tourist_can_view_booking_page(self):
        """Tourist should be able to access booking page."""
        self.client.login(username='viewtourist', password='testpass123')
        response = self.client.get(
            reverse('booking_create', kwargs={'slug': 'bookable-venue'})
        )
        self.assertEqual(response.status_code, 200)

    def test_cancel_booking(self):
        """Tourist should be able to cancel a pending booking."""
        self.client.login(username='viewtourist', password='testpass123')
        booking = Booking.objects.create(
            tourist=self.tourist,
            venue=self.venue,
            booking_date=date.today() + timedelta(days=3),
            booking_time='18:00',
            party_size=4,
            status='pending',
        )
        response = self.client.get(
            reverse('booking_cancel', kwargs={'pk': booking.pk})
        )
        booking.refresh_from_db()
        self.assertEqual(booking.status, 'cancelled')

    def test_booking_list_requires_login(self):
        """Booking list should require authentication."""
        response = self.client.get(reverse('booking_list'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('login', response.url)


class VendorBookingManagementTests(TestCase):
    """Tests for vendor booking management actions."""

    def setUp(self):
        self.client = Client()
        self.category = VenueCategory.objects.create(
            name='Restaurant', slug='restaurant'
        )
        self.vendor_user = User.objects.create_user(
            username='mgmtvendor', password='testpass123', role='vendor'
        )
        self.vendor_profile = VendorProfile.objects.create(
            user=self.vendor_user,
            business_name='Mgmt Biz',
            contact_phone='+65000',
        )
        self.venue = Venue.objects.create(
            name='Vendor Managed',
            slug='vendor-managed',
            category=self.category,
            description='Test',
            address='Test',
            latitude=1.3521,
            longitude=103.8198,
            vendor=self.vendor_profile,
        )
        self.tourist = User.objects.create_user(
            username='mgmttourist', password='testpass123', role='tourist'
        )
        self.booking = Booking.objects.create(
            tourist=self.tourist,
            venue=self.venue,
            booking_date=date.today() + timedelta(days=1),
            booking_time='12:00',
            party_size=2,
            status='pending',
        )

    def test_vendor_confirm_booking(self):
        """Vendor should be able to confirm a pending booking."""
        self.client.login(username='mgmtvendor', password='testpass123')
        self.client.get(
            reverse('booking_manage',
                    kwargs={'pk': self.booking.pk, 'action': 'confirm'})
        )
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, 'confirmed')

    def test_vendor_complete_booking(self):
        """Vendor should be able to mark confirmed booking as completed."""
        self.booking.status = 'confirmed'
        self.booking.save()
        self.client.login(username='mgmtvendor', password='testpass123')
        self.client.get(
            reverse('booking_manage',
                    kwargs={'pk': self.booking.pk, 'action': 'complete'})
        )
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, 'completed')
