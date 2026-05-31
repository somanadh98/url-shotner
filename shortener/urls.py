"""
URL routing for the shortener application.

The app_name enables namespaced URL reversing: reverse('shortener:dashboard')

IMPORTANT: Specific paths must come BEFORE the catch-all <short_code>/ pattern,
otherwise Django would treat 'register' or 'dashboard' as a short code.
"""
from django.urls import path

from . import views

app_name = 'shortener'

urlpatterns = [
    # Public landing page
    path('', views.HomeView.as_view(), name='home'),

    # Authentication (must be before short_code catch-all)
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.CustomLogoutView.as_view(), name='logout'),

    # Authenticated user pages
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),
    path('urls/create/', views.ShortURLCreateView.as_view(), name='url_create'),
    path('urls/', views.ShortURLListView.as_view(), name='url_list'),
    path('urls/<int:pk>/delete/', views.ShortURLDeleteView.as_view(), name='url_delete'),

    # Public redirect — catch-all must be LAST
    path('<str:short_code>/', views.RedirectView.as_view(), name='redirect'),
]
