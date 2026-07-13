"""
URL configuration for TasteLocal project.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from core import views as core_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('venues/', include('venues.urls')),
    path('bookings/', include('bookings.urls')),
    path('reviews/', include('reviews.urls')),
    path('itinerary/', include('itinerary.urls')),
    path('discover/', include('discover.urls')),
    path('set-currency/', core_views.set_currency, name='set_currency'),
    path('', core_views.home, name='home'),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )

# Custom error handlers
handler404 = 'core.views.custom_404'
handler500 = 'core.views.custom_500'
