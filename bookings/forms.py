"""Booking forms for TasteLocal platform."""

from datetime import date
from django import forms
from .models import Booking


class BookingForm(forms.ModelForm):
    """Form for tourists to create a booking."""

    class Meta:
        model = Booking
        fields = ['booking_date', 'booking_time', 'party_size',
                  'special_requests', 'dietary_notes']
        widgets = {
            'booking_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'booking_time': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time',
            }),
            'party_size': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1, 'max': 20,
                'value': 2,
            }),
            'special_requests': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Any special requests? (e.g., high chair, birthday celebration)'
            }),
            'dietary_notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Dietary requirements for this booking'
            }),
        }

    def clean_booking_date(self):
        """Ensure booking date is not in the past."""
        booking_date = self.cleaned_data.get('booking_date')
        if booking_date and booking_date < date.today():
            raise forms.ValidationError(
                'Booking date cannot be in the past. '
                'Please select today or a future date.'
            )
        return booking_date

