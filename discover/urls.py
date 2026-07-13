"""
URL configuration for discover app.
"""

from django.urls import path
from . import views

urlpatterns = [
    path('', views.discover_home, name='discover_home'),
    path('<str:level>/', views.discover_level, name='discover_level'),
    path('story/<int:pk>/', views.food_story_detail, name='food_story_detail'),
]
