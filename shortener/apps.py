from django.apps import AppConfig


class ShortenerConfig(AppConfig):
    """Application configuration for the shortener app."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'shortener'
    verbose_name = 'URL Shortener'
