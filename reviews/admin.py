"""Admin configuration for reviews app."""

from django.contrib import admin
from .models import Review, VendorResponse


class VendorResponseInline(admin.StackedInline):
    model = VendorResponse
    extra = 0
    max_num = 1


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('tourist', 'venue', 'rating', 'title',
                    'is_verified', 'created_at')
    list_filter = ('rating', 'is_verified', 'created_at')
    search_fields = ('tourist__username', 'venue__name', 'title', 'content')
    inlines = [VendorResponseInline]
