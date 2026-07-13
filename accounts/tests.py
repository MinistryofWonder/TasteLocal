"""
Unit tests for accounts app.

Tests cover user creation, role assignment, tourist/vendor registration,
login, logout (POST required), and profile management.
"""

from django.test import TestCase, Client
from django.urls import reverse

from accounts.models import User, TouristProfile, VendorProfile
from core.test_utils import skip_on_template_copy_error


class UserModelTests(TestCase):
    """Tests for the custom User model."""

    def test_create_tourist_user(self):
        """Tourist user should have correct role and properties."""
        user = User.objects.create_user(
            username='tourist1', password='testpass123', role='tourist'
        )
        self.assertEqual(user.role, 'tourist')
        self.assertTrue(user.is_tourist)
        self.assertFalse(user.is_vendor)
        self.assertFalse(user.is_tourism_board)

    def test_create_vendor_user(self):
        """Vendor user should have correct role and properties."""
        user = User.objects.create_user(
            username='vendor1', password='testpass123', role='vendor'
        )
        self.assertEqual(user.role, 'vendor')
        self.assertTrue(user.is_vendor)
        self.assertFalse(user.is_tourist)

    def test_create_tourism_board_user(self):
        """Tourism board user should have correct role and properties."""
        user = User.objects.create_user(
            username='board1', password='testpass123', role='tourism_board'
        )
        self.assertTrue(user.is_tourism_board)

    def test_user_str(self):
        """User string representation includes username and role."""
        user = User.objects.create_user(
            username='testuser', password='testpass123', role='tourist'
        )
        self.assertIn('testuser', str(user))
        self.assertIn('Tourist', str(user))

    def test_default_role_is_tourist(self):
        """Default user role should be tourist."""
        user = User.objects.create_user(
            username='defaultuser', password='testpass123'
        )
        self.assertEqual(user.role, 'tourist')


class TouristRegistrationTests(TestCase):
    """Tests for tourist registration view."""

    def setUp(self):
        self.client = Client()
        self.url = reverse('register_tourist')

    @skip_on_template_copy_error
    def test_registration_page_loads(self):
        """Registration page should return 200."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_successful_tourist_registration(self):
        """Valid tourist registration should create user and profile."""
        data = {
            'username': 'newtourist',
            'email': 'tourist@test.com',
            'first_name': 'Jane',
            'last_name': 'Doe',
            'password1': 'securepass123!',
            'password2': 'securepass123!',
            'country_of_origin': 'Australia',
            'adventure_level': 'curious',
            'preferred_experience': 'all',
            'spice_tolerance': 3,
            'preferred_currency': 'SGD',
        }
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 302)  # Redirect on success

        user = User.objects.get(username='newtourist')
        self.assertEqual(user.role, 'tourist')
        self.assertTrue(hasattr(user, 'tourist_profile'))
        self.assertEqual(user.tourist_profile.country_of_origin, 'Australia')

    def test_authenticated_user_redirected(self):
        """Authenticated user should be redirected away from registration."""
        user = User.objects.create_user(
            username='existing', password='testpass123'
        )
        self.client.login(username='existing', password='testpass123')
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)


class VendorRegistrationTests(TestCase):
    """Tests for vendor registration view."""

    def setUp(self):
        self.client = Client()
        self.url = reverse('register_vendor')

    @skip_on_template_copy_error
    def test_registration_page_loads(self):
        """Vendor registration page should return 200."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_successful_vendor_registration(self):
        """Valid vendor registration should create user and vendor profile."""
        data = {
            'username': 'newvendor',
            'email': 'vendor@test.com',
            'first_name': 'John',
            'last_name': 'Smith',
            'password1': 'securepass123!',
            'password2': 'securepass123!',
            'business_name': 'Test Restaurant',
            'contact_phone': '+6591234567',
        }
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 302)

        user = User.objects.get(username='newvendor')
        self.assertEqual(user.role, 'vendor')
        self.assertTrue(hasattr(user, 'vendor_profile'))
        self.assertEqual(user.vendor_profile.business_name, 'Test Restaurant')


class LoginTests(TestCase):
    """Tests for login view."""

    def setUp(self):
        self.client = Client()
        self.url = reverse('login')
        self.user = User.objects.create_user(
            username='logintest', password='testpass123',
            first_name='Test', role='tourist'
        )

    @skip_on_template_copy_error
    def test_login_page_loads(self):
        """Login page should return 200."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_successful_login(self):
        """Valid credentials should log the user in."""
        response = self.client.post(self.url, {
            'username': 'logintest', 'password': 'testpass123'
        })
        self.assertEqual(response.status_code, 302)

    @skip_on_template_copy_error
    def test_invalid_login(self):
        """Invalid credentials should not log in."""
        response = self.client.post(self.url, {
            'username': 'logintest', 'password': 'wrongpassword'
        })
        self.assertEqual(response.status_code, 200)  # Stays on login page

    @skip_on_template_copy_error
    def test_vendor_login_redirects_to_dashboard(self):
        """Vendor login should redirect to vendor dashboard."""
        vendor_user = User.objects.create_user(
            username='vendorlogin', password='testpass123', role='vendor'
        )
        VendorProfile.objects.create(
            user=vendor_user, business_name='Test', contact_phone='+65000'
        )
        response = self.client.post(self.url, {
            'username': 'vendorlogin', 'password': 'testpass123'
        })
        self.assertRedirects(response, reverse('vendor_dashboard'))


class LogoutTests(TestCase):
    """Tests for logout view."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='logouttest', password='testpass123'
        )
        self.client.login(username='logouttest', password='testpass123')

    def test_logout_requires_post(self):
        """GET request to logout should return 405 (Method Not Allowed)."""
        response = self.client.get(reverse('logout'))
        self.assertEqual(response.status_code, 405)

    def test_logout_via_post(self):
        """POST request should successfully log out."""
        response = self.client.post(reverse('logout'))
        self.assertEqual(response.status_code, 302)


class ProfileTests(TestCase):
    """Tests for profile view."""

    def setUp(self):
        self.client = Client()
        self.url = reverse('profile')

    def test_profile_requires_login(self):
        """Anonymous user should be redirected to login."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertIn('login', response.url)

    @skip_on_template_copy_error
    def test_tourist_profile_loads(self):
        """Tourist profile page should load with form."""
        user = User.objects.create_user(
            username='touristprofile', password='testpass123', role='tourist'
        )
        TouristProfile.objects.create(
            user=user, country_of_origin='Australia'
        )
        self.client.login(username='touristprofile', password='testpass123')
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertIn('profile_form', response.context)
