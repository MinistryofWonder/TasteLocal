"""
Venue forms for TasteLocal platform.

Forms for vendor venue management, menu items, and photo uploads.
"""

from django import forms
from .models import Venue, MenuItem, VenuePhoto, VenueCategory, CuisineType, DietaryTag


class VenueForm(forms.ModelForm):
    """Form for creating and editing venue listings."""

    class Meta:
        model = Venue
        fields = [
            'name', 'category', 'cuisine_types', 'description',
            'address', 'latitude', 'longitude', 'nearest_mrt',
            'price_range', 'dietary_tags',
            'opening_hours', 'accepts_credit_card', 'accepts_paynow',
            'cash_only', 'accepts_reservations',
            'avg_queue_time_peak', 'avg_queue_time_offpeak',
            'best_visit_time', 'ordering_tips',
            'duration_minutes', 'max_group_size',
        ]
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Venue name'
            }),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'cuisine_types': forms.CheckboxSelectMultiple(),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe your venue...'
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Full address'
            }),
            'latitude': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.0000001',
                'placeholder': '1.3521'
            }),
            'longitude': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.0000001',
                'placeholder': '103.8198'
            }),
            'nearest_mrt': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Chinatown MRT'
            }),
            'price_range': forms.Select(attrs={'class': 'form-select'}),
            'dietary_tags': forms.CheckboxSelectMultiple(),
            'opening_hours': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'e.g., Mon-Fri: 10am-9pm\nSat-Sun: 8am-10pm'
            }),
            'accepts_credit_card': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'accepts_paynow': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'cash_only': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'accepts_reservations': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'avg_queue_time_peak': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Minutes'
            }),
            'avg_queue_time_offpeak': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Minutes'
            }),
            'best_visit_time': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Weekday lunchtimes, before 11:30am'
            }),
            'ordering_tips': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Tips for ordering at your venue...'
            }),
            'duration_minutes': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Duration in minutes (tours/classes only)'
            }),
            'max_group_size': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Max group size (tours/classes only)'
            }),
        }


class MenuItemForm(forms.ModelForm):
    """Form for adding/editing menu items."""

    class Meta:
        model = MenuItem
        fields = ['name', 'description', 'price_sgd', 'is_signature',
                  'spice_level', 'dietary_tags', 'image', 'is_available']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Dish name'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Brief description'
            }),
            'price_sgd': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.10',
                'placeholder': 'Price in SGD'
            }),
            'is_signature': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'spice_level': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0, 'max': 5,
            }),
            'dietary_tags': forms.CheckboxSelectMultiple(),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'is_available': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }


class VenuePhotoForm(forms.ModelForm):
    """Form for uploading venue photos."""

    class Meta:
        model = VenuePhoto
        fields = ['image', 'caption', 'is_primary']
        widgets = {
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'caption': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Photo caption'
            }),
            'is_primary': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }
