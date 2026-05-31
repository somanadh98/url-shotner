"""
Utility functions for URL short code generation and absolute URL building.
"""
import re
import secrets
import string
from urllib.parse import urlparse

from django.urls import reverse

# Characters used in short codes (URL-safe alphanumeric)
SHORT_CODE_ALPHABET = string.ascii_letters + string.digits
SHORT_CODE_LENGTH = 8
SHORT_CODE_PATTERN = re.compile(r'^[a-zA-Z0-9]{6,20}$')

# Reserved codes that must never be used as short codes
RESERVED_SHORT_CODES = frozenset({
    'admin', 'register', 'login', 'logout', 'dashboard', 'urls', 'static',
    'media', 'api', 'health', 'favicon', 'robots',
})

ALLOWED_URL_SCHEMES = frozenset({'http', 'https'})


def generate_short_code(length=SHORT_CODE_LENGTH):
    """Generate a cryptographically secure random short code."""
    return ''.join(secrets.choice(SHORT_CODE_ALPHABET) for _ in range(length))


def get_unique_short_code(model_class, length=SHORT_CODE_LENGTH, max_attempts=20):
    """
    Generate a short code guaranteed unique in the database.

    Also avoids reserved route-like codes.
    """
    for _ in range(max_attempts):
        code = generate_short_code(length)
        if code.lower() in RESERVED_SHORT_CODES:
            continue
        if not model_class.objects.filter(short_code=code).exists():
            return code
    raise RuntimeError('Unable to generate a unique short code after multiple attempts.')


def is_valid_short_code(short_code):
    """Validate short code format before database lookup."""
    if not short_code or short_code.lower() in RESERVED_SHORT_CODES:
        return False
    return bool(SHORT_CODE_PATTERN.match(short_code))


def normalize_and_validate_url(url):
    """
    Normalize URL (add https if missing) and validate scheme/host.

    Raises ValueError with a user-friendly message on invalid input.
    """
    url = (url or '').strip()
    if not url:
        raise ValueError('URL is required.')

    # Block dangerous schemes (javascript:, mailto:, data:, etc.)
    if re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:', url) and not url.startswith(('http://', 'https://')):
        raise ValueError('Only HTTP and HTTPS URLs are allowed.')

    if not url.startswith(('http://', 'https://')):
        url = f'https://{url}'

    parsed = urlparse(url)

    if parsed.scheme not in ALLOWED_URL_SCHEMES:
        raise ValueError('Only HTTP and HTTPS URLs are allowed.')

    if not parsed.netloc:
        raise ValueError('Enter a valid URL with a domain name.')

    if parsed.username or parsed.password:
        raise ValueError('URLs with embedded credentials are not allowed.')

    return url


def build_short_url(request, short_code):
    """
    Build a full absolute short URL for the current request domain.

    Uses reverse() for the path and request.build_absolute_uri() for the
    scheme/host — works in development and behind production proxies when
    SECURE_PROXY_SSL_HEADER is configured.
    """
    path = reverse('shortener:redirect', kwargs={'short_code': short_code})
    return request.build_absolute_uri(path)
