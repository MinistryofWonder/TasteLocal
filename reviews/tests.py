"""
Unit tests for reviews app.

Tests cover review creation, duplicate prevention, venue rating update,
vendor response, and access control.
"""

from datetime import date

from django.test import TestCase, Client
from django.urls import reverse

from accounts.models import User, VendorProfile, TouristProfile
from core.test_utils import skip_on_template_copy_error
from reviews.models import Review, VendorResponse
from venues.models import Venue, VenueCategory


class ReviewModelTests(TestCase):
    """Tests for the Review model."""

    def setUp(self):
        self.category = VenueCategory.objects.create(
            name='Restaurant', slug='restaurant'
        )
        self.venue = Venue.objects.create(
            name='Review Test Venue',
            slug='review-test-venue',
            category=self.category,
            description='Test',
            address='Test',
            latitude=1.3521,
            longitude=103.8198,
        )
        self.tourist = User.objects.create_user(
            username='reviewer', password='testpass123', role='tourist'
        )

    def test_review_creation(self):
        """Review should be created with correct fields."""
        review = Review.objects.create(
            venue=self.venue,
            tourist=self.tourist,
            rating=5,
            title='Amazing!',
            content='Best food ever.',
            visit_date=date.today(),
        )
        self.assertEqual(review.rating, 5)
        self.assertIn('reviewer', str(review))
        self.assertIn('5★', str(review))

    def test_duplicate_review_prevented(self):
        """Same tourist cannot review same venue twice (unique_together)."""
        Review.objects.create(
            venue=self.venue,
            tourist=self.tourist,
            rating=5,
            title='First review',
            content='Great',
            visit_date=date.today(),
        )
        from django.db import IntegrityError
        with self.assertRaises(IntegrityError):
            Review.objects.create(
                venue=self.venue,
                tourist=self.tourist,
                rating=3,
                title='Second review',
                content='Trying again',
                visit_date=date.today(),
            )


class ReviewViewTests(TestCase):
    """Tests for review views."""

    def setUp(self):
        self.client = Client()
        self.category = VenueCategory.objects.create(
            name='Restaurant', slug='restaurant'
        )
        self.venue = Venue.objects.create(
            name='Reviewable Venue',
            slug='reviewable-venue',
            category=self.category,
            description='Test',
            address='Test',
            latitude=1.3521,
            longitude=103.8198,
        )
        self.tourist = User.objects.create_user(
            username='revtourist', password='testpass123', role='tourist'
        )
        TouristProfile.objects.create(
            user=self.tourist, country_of_origin='UK'
        )

    def test_review_page_requires_tourist(self):
        """Only tourists should be able to write reviews."""
        vendor = User.objects.create_user(
            username='revvendor', password='testpass123', role='vendor'
        )
        self.client.login(username='revvendor', password='testpass123')
        response = self.client.get(
            reverse('review_create', kwargs={'slug': 'reviewable-venue'})
        )
        self.assertEqual(response.status_code, 302)

    @skip_on_template_copy_error
    def test_tourist_can_write_review(self):
        """Tourist should be able to access review form."""
        self.client.login(username='revtourist', password='testpass123')
        response = self.client.get(
            reverse('review_create', kwargs={'slug': 'reviewable-venue'})
        )
        self.assertEqual(response.status_code, 200)

    def test_review_updates_venue_rating(self):
        """Submitting a review should update the venue's avg_rating."""
        self.client.login(username='revtourist', password='testpass123')
        self.client.post(
            reverse('review_create', kwargs={'slug': 'reviewable-venue'}),
            {
                'rating': 4,
                'title': 'Good food',
                'content': 'Really enjoyed the meal.',
                'visit_date': date.today().isoformat(),
            }
        )
        self.venue.refresh_from_db()
        self.assertEqual(self.venue.avg_rating, 4.0)
        self.assertEqual(self.venue.total_reviews, 1)

    def test_duplicate_review_redirects(self):
        """Tourist who already reviewed should be redirected."""
        Review.objects.create(
            venue=self.venue,
            tourist=self.tourist,
            rating=5,
            title='Already reviewed',
            content='Done',
            visit_date=date.today(),
        )
        self.client.login(username='revtourist', password='testpass123')
        response = self.client.get(
            reverse('review_create', kwargs={'slug': 'reviewable-venue'})
        )
        self.assertEqual(response.status_code, 302)


class VendorResponseTests(TestCase):
    """Tests for vendor response to reviews."""

    def setUp(self):
        self.client = Client()
        self.category = VenueCategory.objects.create(
            name='Restaurant', slug='restaurant'
        )
        self.vendor_user = User.objects.create_user(
            username='respvendor', password='testpass123', role='vendor'
        )
        self.vendor_profile = VendorProfile.objects.create(
            user=self.vendor_user,
            business_name='Response Biz',
            contact_phone='+65000',
        )
        self.venue = Venue.objects.create(
            name='Response Venue',
            slug='response-venue',
            category=self.category,
            description='Test',
            address='Test',
            latitude=1.3521,
            longitude=103.8198,
            vendor=self.vendor_profile,
        )
        self.tourist = User.objects.create_user(
            username='resptourist', password='testpass123', role='tourist'
        )
        self.review = Review.objects.create(
            venue=self.venue,
            tourist=self.tourist,
            rating=4,
            title='Good',
            content='Nice food',
            visit_date=date.today(),
        )

    def test_vendor_can_respond(self):
        """Vendor should be able to respond to a review."""
        self.client.login(username='respvendor', password='testpass123')
        response = self.client.post(
            reverse('vendor_respond', kwargs={'review_id': self.review.pk}),
            {'content': 'Thank you for your review!'}
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(VendorResponse.objects.filter(
            review=self.review
        ).exists())

    def test_duplicate_response_prevented(self):
        """Vendor should not respond twice to same review."""
        VendorResponse.objects.create(
            review=self.review,
            vendor=self.vendor_profile,
            content='Already responded',
        )
        self.client.login(username='respvendor', password='testpass123')
        response = self.client.get(
            reverse('vendor_respond', kwargs={'review_id': self.review.pk})
        )
        self.assertEqual(response.status_code, 302)
