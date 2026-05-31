"""
Tests for the URL Shortener application.

Run with: python manage.py test shortener
"""
from django.contrib.auth.models import User
from django.test import Client, RequestFactory, TestCase, override_settings
from django.urls import reverse

from .models import ShortURL
from .utils import build_short_url, is_valid_short_code, normalize_and_validate_url


class URLValidationTests(TestCase):
    """Test URL normalization and validation."""

    def test_adds_https_scheme(self):
        self.assertEqual(
            normalize_and_validate_url('example.com'),
            'https://example.com',
        )

    def test_rejects_javascript_scheme(self):
        with self.assertRaises(ValueError):
            normalize_and_validate_url('javascript:alert(1)')

    def test_rejects_empty_url(self):
        with self.assertRaises(ValueError):
            normalize_and_validate_url('')


class ShortCodeValidationTests(TestCase):
    """Test short code format validation."""

    def test_valid_code(self):
        self.assertTrue(is_valid_short_code('abc12345'))

    def test_reserved_code_invalid(self):
        self.assertFalse(is_valid_short_code('admin'))

    def test_invalid_characters(self):
        self.assertFalse(is_valid_short_code('bad/code'))


class BuildShortURLTests(TestCase):
    """Test absolute URL generation."""

    def setUp(self):
        self.factory = RequestFactory()

    @override_settings(ALLOWED_HOSTS=['myapp.onrender.com', '127.0.0.1', 'testserver'])
    def test_build_absolute_uri_uses_request_host(self):
        request = self.factory.get('/', HTTP_HOST='myapp.onrender.com', secure=True)
        url = build_short_url(request, 'abc12345')
        self.assertEqual(url, 'https://myapp.onrender.com/abc12345/')

    def test_build_absolute_uri_localhost(self):
        request = self.factory.get('/', HTTP_HOST='127.0.0.1:8000')
        url = build_short_url(request, 'xyz98765')
        self.assertEqual(url, 'http://127.0.0.1:8000/xyz98765/')


class ShortURLModelTests(TestCase):
    """Test model behavior and short code generation."""

    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='pass12345')

    def test_short_code_generated_on_save(self):
        url = ShortURL.objects.create(
            original_url='https://example.com',
            owner=self.user,
        )
        self.assertTrue(len(url.short_code) >= 6)
        self.assertEqual(url.click_count, 0)

    def test_record_click_atomic_increments_counter(self):
        url = ShortURL.objects.create(
            original_url='https://example.com',
            owner=self.user,
        )
        updated = ShortURL.record_click_atomic(url.short_code)
        self.assertEqual(updated, 1)
        url.refresh_from_db()
        self.assertEqual(url.click_count, 1)
        self.assertIsNotNone(url.last_accessed)


class RedirectViewTests(TestCase):
    """Test public redirect endpoint."""

    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='pass12345')
        self.short_url = ShortURL.objects.create(
            original_url='https://django-project.com',
            owner=self.user,
        )
        self.client = Client()

    def test_valid_redirect(self):
        response = self.client.get(
            reverse('shortener:redirect', kwargs={'short_code': self.short_url.short_code})
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, 'https://django-project.com')

    def test_invalid_short_code_returns_404(self):
        response = self.client.get(
            reverse('shortener:redirect', kwargs={'short_code': 'nonexistent'})
        )
        self.assertEqual(response.status_code, 404)

    def test_invalid_short_code_format_returns_404(self):
        response = self.client.get('/ab/')
        self.assertEqual(response.status_code, 404)

    def test_click_count_updated_on_redirect(self):
        self.client.get(
            reverse('shortener:redirect', kwargs={'short_code': self.short_url.short_code})
        )
        self.short_url.refresh_from_db()
        self.assertEqual(self.short_url.click_count, 1)


class AuthenticationTests(TestCase):
    """Test login-required views."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='pass12345')

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse('shortener:dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)

    def test_user_sees_only_own_urls(self):
        other_user = User.objects.create_user(username='other', password='pass12345')
        ShortURL.objects.create(original_url='https://mine.com', owner=self.user)
        ShortURL.objects.create(original_url='https://theirs.com', owner=other_user)

        self.client.login(username='testuser', password='pass12345')
        response = self.client.get(reverse('shortener:url_list'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['urls']), 1)


@override_settings(DEBUG=False)
class CustomErrorPageTests(TestCase):
    """Custom error handlers are wired (production mode)."""

    def test_404_page_for_unknown_route(self):
        response = self.client.get('/does-not-exist-route/')
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, 'Page not found', status_code=404)
