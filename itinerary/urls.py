"""
URL configuration for itinerary app.
"""

from django.urls import path
from . import views

urlpatterns = [
    path('', views.itinerary_list, name='itinerary_list'),
    path('create/', views.itinerary_create, name='itinerary_create'),
    path('<int:pk>/', views.itinerary_detail, name='itinerary_detail'),
    path('<int:pk>/edit/', views.itinerary_edit, name='itinerary_edit'),
    path('<int:pk>/delete/', views.itinerary_delete, name='itinerary_delete'),
    path('<int:pk>/add/', views.itinerary_add_venue, name='itinerary_add_venue'),
    path('<int:pk>/remove/<int:item_id>/', views.itinerary_remove_item, name='itinerary_remove_item'),
    path('<int:pk>/reorder/', views.itinerary_reorder, name='itinerary_reorder'),
    path('shared/<int:pk>/', views.itinerary_public, name='itinerary_public'),
    path('add-venue/<slug:slug>/', views.add_to_itinerary, name='add_to_itinerary'),
]
