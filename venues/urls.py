"""URL configuration for venues app."""

from django.urls import path
from . import views

urlpatterns = [
    # Public
    path('search/', views.venue_search, name='venue_search'),
    path('map/', views.map_view, name='venue_map'),
    path('hawker/<int:pk>/', views.hawker_centre_detail, name='hawker_centre_detail'),
    path('<slug:slug>/', views.venue_detail, name='venue_detail'),

    # Vendor Management
    path('vendor/dashboard/', views.vendor_dashboard, name='vendor_dashboard'),
    path('vendor/venue/add/', views.venue_create, name='venue_create'),
    path('vendor/venue/<slug:slug>/edit/', views.venue_edit, name='venue_edit'),
    path('vendor/venue/<slug:slug>/manage/', views.venue_manage, name='venue_manage'),
    path('vendor/venue/<slug:slug>/menu/add/', views.menu_item_add, name='menu_item_add'),
    path('vendor/venue/<slug:slug>/menu/<int:item_id>/delete/', views.menu_item_delete, name='menu_item_delete'),
    path('vendor/venue/<slug:slug>/photo/add/', views.venue_photo_add, name='venue_photo_add'),
]
