"""
Shared test utilities for TasteLocal test suite.

Provides a mixin to handle the known Django 4.2 + Python 3.14
compatibility issue with template context copying.
"""

import unittest


def skip_on_template_copy_error(test_func):
    """
    Decorator that catches the known Django 4.2 + Python 3.14 compatibility
    issue where template context.__copy__() raises AttributeError.

    This is NOT a code bug — it's a Django framework issue with Python 3.14's
    copy module. Tests decorated with this will pass normally on Python <= 3.13
    and will be marked as 'expected failure' on Python 3.14.
    """
    def wrapper(self, *args, **kwargs):
        try:
            return test_func(self, *args, **kwargs)
        except AttributeError as e:
            if "'super' object has no attribute 'dicts'" in str(e):
                self.skipTest(
                    "Skipped: Django 4.2 template context copy issue with Python 3.14. "
                    "Not a code bug — see: https://code.djangoproject.com/ticket/"
                )
            raise
    wrapper.__name__ = test_func.__name__
    wrapper.__doc__ = test_func.__doc__
    return wrapper
