"""
Authentication forms for TasteLocal platform.

Provides registration forms for tourists and vendors, login form,
and profile editing forms.
"""

from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User, TouristProfile, VendorProfile


class TouristRegistrationForm(UserCreationForm):
    """Registration form for tourist users (Step 1: Account details)."""
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'your@email.com'
        })
    )
    first_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'First name'
        })
    )
    last_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Last name'
        })
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name',
                  'password1', 'password2')
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Choose a username'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Password (min 8 characters)'
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Confirm password'
        })

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'tourist'
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user


class TouristProfileForm(forms.ModelForm):
    """Profile form for tourist experience profiling (Step 2)."""

    class Meta:
        model = TouristProfile
        fields = ('country_of_origin', 'adventure_level',
                  'preferred_experience', 'spice_tolerance',
                  'texture_adventurous', 'cultural_curiosity',
                  'dietary_requirements',
                  'preferred_currency', 'trip_start_date', 'trip_end_date')
        widgets = {
            'country_of_origin': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Australia'
            }),
            'adventure_level': forms.Select(attrs={
                'class': 'form-select'
            }),
            'preferred_experience': forms.Select(attrs={
                'class': 'form-select'
            }),
            'spice_tolerance': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1, 'max': 5,
            }),
            'texture_adventurous': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'cultural_curiosity': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'dietary_requirements': forms.CheckboxSelectMultiple(),
            'preferred_currency': forms.Select(
                choices=[
                    ('SGD', 'SGD - Singapore Dollar'),
                    ('USD', 'USD - US Dollar'),
                    ('EUR', 'EUR - Euro'),
                    ('GBP', 'GBP - British Pound'),
                    ('AUD', 'AUD - Australian Dollar'),
                    ('JPY', 'JPY - Japanese Yen'),
                    ('AED', 'AED - UAE Dirham'),
                    ('MYR', 'MYR - Malaysian Ringgit'),
                    ('INR', 'INR - Indian Rupee'),
                    ('CNY', 'CNY - Chinese Yuan'),
                    ('KRW', 'KRW - South Korean Won'),
                    ('THB', 'THB - Thai Baht'),
                    ('IDR', 'IDR - Indonesian Rupiah'),
                    ('TWD', 'TWD - Taiwan Dollar'),
                ],
                attrs={'class': 'form-select'}
            ),
            'trip_start_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'trip_end_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
        }


class VendorRegistrationForm(UserCreationForm):
    """Registration form for vendor users."""
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'business@email.com'
        })
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name',
                  'password1', 'password2')
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Choose a username'
            }),
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'First name'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Last name'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Password (min 8 characters)'
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Confirm password'
        })

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'vendor'
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user


class VendorProfileForm(forms.ModelForm):
    """Profile form for vendor business details."""

    class Meta:
        model = VendorProfile
        fields = ('business_name', 'business_registration',
                  'contact_phone', 'website')
        widgets = {
            'business_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Your business name'
            }),
            'business_registration': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'UEN / Business reg. number (optional)'
            }),
            'contact_phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+65 XXXX XXXX'
            }),
            'website': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://yourwebsite.com (optional)'
            }),
        }


class CustomLoginForm(AuthenticationForm):
    """Styled login form."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Username'
        })
        self.fields['password'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Password'
        })
