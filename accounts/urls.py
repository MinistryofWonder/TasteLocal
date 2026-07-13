"""URL configuration for accounts app."""

from django.urls import path
from . import views

urlpatterns = [
    path('register/tourist/', views.register_tourist, name='register_tourist'),
    path('register/vendor/', views.register_vendor, name='register_vendor'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('profile/', views.profile, name='profile'),
]
