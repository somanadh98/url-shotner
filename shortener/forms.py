"""
Django forms for user input validation and rendering.
"""
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError

from .models import ShortURL
from .utils import normalize_and_validate_url


class ShortURLForm(forms.ModelForm):
    """Form for creating a new shortened URL."""

    class Meta:
        model = ShortURL
        fields = ['original_url']
        widgets = {
            'original_url': forms.URLInput(
                attrs={
                    'class': 'form-control form-control-lg',
                    'placeholder': 'https://example.com/your-long-url',
                    'autofocus': True,
                }
            ),
        }
        labels = {
            'original_url': 'Long URL',
        }

    def clean_original_url(self):
        """Validate and normalize the destination URL."""
        url = self.cleaned_data.get('original_url', '')
        try:
            return normalize_and_validate_url(url)
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc


class UserRegisterForm(UserCreationForm):
    """Extended registration form with email field."""

    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'you@example.com'}),
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name in ('username', 'password1', 'password2'):
            self.fields[field_name].widget.attrs.update({'class': 'form-control'})


class URLSearchForm(forms.Form):
    """Simple search form for filtering user's URLs."""

    q = forms.CharField(
        required=False,
        label='Search',
        widget=forms.TextInput(
            attrs={
                'class': 'form-control',
                'placeholder': 'Search by URL or short code...',
            }
        ),
    )
