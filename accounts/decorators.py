"""
Role-based access control decorators for TasteLocal platform.

Usage:
    @tourist_required
    def my_tourist_view(request):
        ...

    @vendor_required
    def my_vendor_view(request):
        ...
"""

from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required


def role_required(allowed_roles):
    """
    Decorator that restricts view access to users with specific roles.
    Redirects to home page with an error message if the user's role
    doesn't match.
    """
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):
            if request.user.role in allowed_roles:
                return view_func(request, *args, **kwargs)
            messages.error(
                request,
                'You do not have permission to access this page.'
            )
            return redirect('home')
        return wrapper
    return decorator


def tourist_required(view_func):
    """Restrict access to tourist users only."""
    return role_required(['tourist'])(view_func)


def vendor_required(view_func):
    """Restrict access to vendor users only."""
    return role_required(['vendor'])(view_func)


def tourism_board_required(view_func):
    """Restrict access to tourism board users only."""
    return role_required(['tourism_board'])(view_func)


def vendor_or_admin_required(view_func):
    """Restrict access to vendor or admin users."""
    return role_required(['vendor', 'admin'])(view_func)
