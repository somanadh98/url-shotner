"""
Class-based views for the URL Shortener.
"""
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.db.models import Q, Sum
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, DeleteView, ListView, TemplateView

from .forms import ShortURLForm, URLSearchForm, UserRegisterForm
from .models import ShortURL
from .utils import build_short_url, is_valid_short_code


class HomeView(TemplateView):
    """Public landing page."""

    template_name = 'shortener/home.html'


class RegisterView(CreateView):
    """User registration with automatic login after signup."""

    form_class = UserRegisterForm
    template_name = 'shortener/auth/register.html'
    success_url = reverse_lazy('shortener:dashboard')

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        messages.success(self.request, 'Welcome! Your account has been created.')
        return response


class CustomLoginView(LoginView):
    """Login page using Django's built-in authentication."""

    template_name = 'shortener/auth/login.html'
    redirect_authenticated_user = True

    def form_valid(self, form):
        messages.success(self.request, f'Welcome back, {form.get_user().username}!')
        return super().form_valid(form)


class CustomLogoutView(LogoutView):
    """Logout and redirect to home."""

    next_page = reverse_lazy('shortener:home')

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            messages.info(request, 'You have been logged out.')
        return super().dispatch(request, *args, **kwargs)


class DashboardView(LoginRequiredMixin, TemplateView):
    """User dashboard with aggregate statistics."""

    template_name = 'shortener/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_urls = ShortURL.objects.filter(owner=self.request.user)
        context['total_urls'] = user_urls.count()
        context['total_clicks'] = user_urls.aggregate(total=Sum('click_count'))['total'] or 0
        context['recent_urls'] = user_urls[:5]
        return context


class ShortURLCreateView(LoginRequiredMixin, CreateView):
    """Create a new shortened URL for the logged-in user."""

    model = ShortURL
    form_class = ShortURLForm
    template_name = 'shortener/url_form.html'
    success_url = reverse_lazy('shortener:url_list')

    def form_valid(self, form):
        form.instance.owner = self.request.user
        response = super().form_valid(form)
        absolute_url = build_short_url(self.request, self.object.short_code)
        messages.success(
            self.request,
            f'URL shortened successfully! Your link: {absolute_url}',
        )
        return response


class ShortURLListView(LoginRequiredMixin, ListView):
    """List all URLs belonging to the current user with optional search."""

    model = ShortURL
    template_name = 'shortener/url_list.html'
    context_object_name = 'urls'
    paginate_by = 10

    def get_queryset(self):
        queryset = ShortURL.objects.filter(owner=self.request.user)
        search_query = self.request.GET.get('q', '').strip()
        if search_query:
            queryset = queryset.filter(
                Q(original_url__icontains=search_query)
                | Q(short_code__icontains=search_query)
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_form'] = URLSearchForm(self.request.GET)
        return context


class ShortURLDeleteView(LoginRequiredMixin, DeleteView):
    """Delete a URL — only if owned by the current user."""

    model = ShortURL
    template_name = 'shortener/url_confirm_delete.html'
    success_url = reverse_lazy('shortener:url_list')
    context_object_name = 'url_obj'

    def get_queryset(self):
        return ShortURL.objects.filter(owner=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, 'Short URL deleted successfully.')
        return super().form_valid(form)


class RedirectView(View):
    """
    Public redirect endpoint — no login required.

    Validates short code format, records analytics atomically, then redirects.
    """

    def get(self, request, short_code):
        if not is_valid_short_code(short_code):
            raise Http404('Invalid short link.')

        short_url = get_object_or_404(ShortURL, short_code=short_code)

        # Atomic analytics update (safe under concurrent requests)
        ShortURL.record_click_atomic(short_code)

        return redirect(short_url.original_url)


def custom_page_not_found(request, exception):
    """Custom 404 page for invalid routes and short codes."""
    return render(request, '404.html', status=404)


def custom_server_error(request):
    """Custom 500 page for unhandled server errors."""
    return render(request, '500.html', status=500)
