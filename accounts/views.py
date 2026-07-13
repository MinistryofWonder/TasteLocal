"""
Account views for TasteLocal platform.

Handles tourist registration (multi-step), vendor registration,
login, logout, and profile management.
"""

from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .forms import (
    TouristRegistrationForm, TouristProfileForm,
    VendorRegistrationForm, VendorProfileForm,
    CustomLoginForm,
)
from .models import TouristProfile, VendorProfile


def register_tourist(request):
    """
    Tourist registration view.
    Step 1: Create user account.
    Step 2: Fill in experience profile.
    """
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        user_form = TouristRegistrationForm(request.POST)
        profile_form = TouristProfileForm(request.POST)

        if user_form.is_valid() and profile_form.is_valid():
            user = user_form.save()
            profile = profile_form.save(commit=False)
            profile.user = user
            profile.save()
            # Save dietary requirements (M2M field)
            profile_form.save_m2m()

            login(request, user)
            messages.success(
                request,
                f'Welcome to TasteLocal, {user.first_name}! '
                f'Your taste profile has been created.'
            )
            return redirect('home')
    else:
        user_form = TouristRegistrationForm()
        profile_form = TouristProfileForm()

    return render(request, 'accounts/register_tourist.html', {
        'user_form': user_form,
        'profile_form': profile_form,
    })


def register_vendor(request):
    """
    Vendor registration view.
    Creates user account and vendor profile in one step.
    """
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        user_form = VendorRegistrationForm(request.POST)
        profile_form = VendorProfileForm(request.POST)

        if user_form.is_valid() and profile_form.is_valid():
            user = user_form.save()
            profile = profile_form.save(commit=False)
            profile.user = user
            profile.save()

            login(request, user)
            messages.success(
                request,
                f'Welcome to TasteLocal, {user.first_name}! '
                f'Your vendor account has been created. '
                f'You can start adding your venues once verified.'
            )
            return redirect('home')
    else:
        user_form = VendorRegistrationForm()
        profile_form = VendorProfileForm()

    return render(request, 'accounts/register_vendor.html', {
        'user_form': user_form,
        'profile_form': profile_form,
    })


def user_login(request):
    """Custom login view using styled form."""
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = CustomLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name}!')

            # Role-based redirect
            next_url = request.GET.get('next')
            if next_url:
                return redirect(next_url)
            if user.is_vendor:
                return redirect('vendor_dashboard')
            elif user.is_tourism_board:
                return redirect('home')  # Will be analytics dashboard later
            return redirect('home')
    else:
        form = CustomLoginForm()

    return render(request, 'accounts/login.html', {
        'form': form,
    })


@require_POST
def user_logout(request):
    """Logout and redirect to home. Requires POST to prevent CSRF attacks."""
    logout(request)
    messages.info(request, 'You have been logged out. See you soon!')
    return redirect('home')


@login_required
def profile(request):
    """View and edit user profile."""
    user = request.user
    context = {'user': user}

    if user.is_tourist:
        try:
            tourist_profile = user.tourist_profile
        except TouristProfile.DoesNotExist:
            tourist_profile = TouristProfile.objects.create(
                user=user,
                country_of_origin='',
                adventure_level='curious',
                preferred_experience='all',
            )

        if request.method == 'POST':
            profile_form = TouristProfileForm(
                request.POST, instance=tourist_profile
            )
            if profile_form.is_valid():
                profile_form.save()
                messages.success(request, 'Profile updated successfully!')
                return redirect('profile')
        else:
            profile_form = TouristProfileForm(instance=tourist_profile)

        context['profile_form'] = profile_form
        context['tourist_profile'] = tourist_profile

    elif user.is_vendor:
        try:
            vendor_profile = user.vendor_profile
        except VendorProfile.DoesNotExist:
            vendor_profile = VendorProfile.objects.create(
                user=user,
                business_name='',
                contact_phone='',
            )

        if request.method == 'POST':
            profile_form = VendorProfileForm(
                request.POST, instance=vendor_profile
            )
            if profile_form.is_valid():
                profile_form.save()
                messages.success(request, 'Profile updated successfully!')
                return redirect('profile')
        else:
            profile_form = VendorProfileForm(instance=vendor_profile)

        context['profile_form'] = profile_form
        context['vendor_profile'] = vendor_profile

    return render(request, 'accounts/profile.html', context)
