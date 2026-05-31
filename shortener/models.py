"""
Database models for the URL Shortener.
"""
from django.conf import settings
from django.db import models
from django.db.models import F
from django.urls import reverse
from django.utils import timezone

from .utils import get_unique_short_code


class ShortURL(models.Model):
    """Represents a shortened URL and its analytics metadata."""

    original_url = models.URLField(
        max_length=2048,
        help_text='The full destination URL users will be redirected to.',
    )
    short_code = models.CharField(
        max_length=20,
        unique=True,
        db_index=True,
        help_text='Unique identifier used in the shortened link.',
    )
    click_count = models.PositiveIntegerField(
        default=0,
        help_text='Number of times this short link has been visited.',
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text='When this short URL was first created.',
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text='When this record was last modified.',
    )
    last_accessed = models.DateTimeField(
        null=True,
        blank=True,
        help_text='When this short URL was last clicked.',
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='short_urls',
        help_text='The user who created this short URL.',
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Short URL'
        verbose_name_plural = 'Short URLs'

    def __str__(self):
        return f'{self.short_code} -> {self.original_url[:50]}'

    def save(self, *args, **kwargs):
        """Auto-generate a unique short_code on first save if not provided."""
        if not self.short_code:
            self.short_code = get_unique_short_code(ShortURL)
        super().save(*args, **kwargs)

    def get_redirect_path(self):
        """Relative path for this short link (use with build_absolute_uri)."""
        return reverse('shortener:redirect', kwargs={'short_code': self.short_code})

    def get_absolute_short_url(self, request):
        """Full absolute short URL based on the current request domain."""
        from .utils import build_short_url

        return build_short_url(request, self.short_code)

    @classmethod
    def record_click_atomic(cls, short_code):
        """
        Atomically increment click_count and update timestamps.

        Uses F() expressions to avoid race conditions under concurrent clicks.
        Returns the number of rows updated (0 if short code not found).
        """
        now = timezone.now()
        return cls.objects.filter(short_code=short_code).update(
            click_count=F('click_count') + 1,
            last_accessed=now,
            updated_at=now,
        )
