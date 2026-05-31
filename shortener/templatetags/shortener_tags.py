"""
Template tags for building absolute short URLs in templates.
"""
from django import template

from shortener.utils import build_short_url

register = template.Library()


@register.simple_tag(takes_context=True)
def absolute_short_url(context, short_url):
    """
    Return the full absolute short URL for a ShortURL instance.

    Usage: {% absolute_short_url url %}
    """
    request = context['request']
    return build_short_url(request, short_url.short_code)
