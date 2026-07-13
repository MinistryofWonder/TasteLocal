"""URL configuration for bookings app."""

from django.urls import path
from . import views

urlpatterns = [
    path('book/<slug:slug>/', views.booking_create, name='booking_create'),
    path('my-bookings/', views.booking_list, name='booking_list'),
    path('cancel/<int:pk>/', views.booking_cancel, name='booking_cancel'),
    path('manage/<int:pk>/<str:action>/', views.booking_manage, name='booking_manage'),
]
