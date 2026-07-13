"""
Itinerary forms for TasteLocal platform.
"""

from django import forms
from .models import Itinerary, ItineraryItem
from venues.models import Venue


class ItineraryForm(forms.ModelForm):
    """Form for creating/editing an itinerary."""
    class Meta:
        model = Itinerary
        fields = ['title', 'date', 'notes', 'is_public']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Day 1: Hawker Adventure',
            }),
            'date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Any notes about this day...',
            }),
            'is_public': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class ItineraryItemForm(forms.ModelForm):
    """Form for adding a venue to an itinerary."""
    venue = forms.ModelChoiceField(
        queryset=Venue.objects.filter(is_active=True),
        widget=forms.Select(attrs={'class': 'form-select'}),
    )

    class Meta:
        model = ItineraryItem
        fields = ['venue', 'planned_time', 'notes']
        widgets = {
            'planned_time': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time',
            }),
            'notes': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Try the signature Laksa!',
            }),
        }


class AddToItineraryForm(forms.Form):
    """Quick-add a venue to an existing itinerary from the venue detail page."""
    itinerary = forms.ModelChoiceField(
        queryset=Itinerary.objects.none(),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Select Itinerary',
    )
    planned_time = forms.TimeField(
        required=False,
        widget=forms.TimeInput(attrs={
            'class': 'form-control',
            'type': 'time',
        }),
    )
    notes = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Notes for this stop...',
        }),
    )

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['itinerary'].queryset = Itinerary.objects.filter(
            tourist=user
        ).order_by('date')
