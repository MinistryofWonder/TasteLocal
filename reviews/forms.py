"""Review forms for TasteLocal platform."""

from django import forms
from .models import Review, VendorResponse


class ReviewForm(forms.ModelForm):
    """Form for tourists to submit a review."""

    class Meta:
        model = Review
        fields = ['rating', 'title', 'content', 'visit_date', 'photo']
        widgets = {
            'rating': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1, 'max': 5,
                'value': 5,
            }),
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Summarise your experience'
            }),
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Tell us about your experience...'
            }),
            'visit_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'photo': forms.FileInput(attrs={'class': 'form-control'}),
        }


class VendorResponseForm(forms.ModelForm):
    """Form for vendors to respond to a review."""

    class Meta:
        model = VendorResponse
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Thank the reviewer or address their feedback...'
            }),
        }
