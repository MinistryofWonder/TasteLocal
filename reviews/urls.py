"""URL configuration for reviews app."""

from django.urls import path
from . import views

urlpatterns = [
    path('write/<slug:slug>/', views.review_create, name='review_create'),
    path('respond/<int:review_id>/', views.vendor_respond, name='vendor_respond'),
]
