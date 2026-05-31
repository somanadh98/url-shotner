"""
Root URL configuration for the URL Shortener project.
"""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('shortener.urls')),
]

handler404 = 'shortener.views.custom_page_not_found'
handler500 = 'shortener.views.custom_server_error'
