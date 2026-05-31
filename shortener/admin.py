"""
Django Admin configuration for managing URLs and users.

The admin site is auto-generated from model definitions and customized here.
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User

from .models import ShortURL


@admin.register(ShortURL)
class ShortURLAdmin(admin.ModelAdmin):
    """Admin interface for ShortURL with search, filters, and read-only analytics."""

    list_display = (
        'short_code',
        'original_url',
        'owner',
        'click_count',
        'created_at',
        'last_accessed',
    )
    list_filter = ('created_at', 'owner')
    search_fields = ('short_code', 'original_url', 'owner__username')
    readonly_fields = (
        'short_code',
        'click_count',
        'created_at',
        'updated_at',
        'last_accessed',
    )
    ordering = ('-created_at',)
    date_hierarchy = 'created_at'

    fieldsets = (
        (None, {
            'fields': ('original_url', 'short_code', 'owner'),
        }),
        ('Analytics', {
            'fields': ('click_count', 'created_at', 'updated_at', 'last_accessed'),
        }),
    )


# Re-register User admin with search enhancements
admin.site.unregister(User)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Enhanced user admin with email search."""

    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name')
