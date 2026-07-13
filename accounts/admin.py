"""Admin configuration for accounts app."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User, TouristProfile, VendorProfile


class TouristProfileInline(admin.StackedInline):
    """Inline tourist profile on the User admin page."""
    model = TouristProfile
    can_delete = False
    verbose_name = 'Tourist Profile'
    verbose_name_plural = 'Tourist Profile'
    fk_name = 'user'


class VendorProfileInline(admin.StackedInline):
    """Inline vendor profile on the User admin page."""
    model = VendorProfile
    can_delete = False
    verbose_name = 'Vendor Profile'
    verbose_name_plural = 'Vendor Profile'
    fk_name = 'user'


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Custom User admin with role display and profile inlines."""
    list_display = ('username', 'email', 'role', 'is_active', 'date_joined')
    list_filter = ('role', 'is_active', 'is_staff')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-date_joined',)

    # Add role field to the standard UserAdmin fieldsets
    fieldsets = BaseUserAdmin.fieldsets + (
        ('TasteLocal', {
            'fields': ('role', 'profile_photo'),
        }),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('TasteLocal', {
            'fields': ('role',),
        }),
    )

    def get_inlines(self, request, obj=None):
        """Show relevant profile inline based on user role."""
        if obj is None:
            return []
        if obj.role == 'tourist':
            return [TouristProfileInline]
        elif obj.role == 'vendor':
            return [VendorProfileInline]
        return []


@admin.register(TouristProfile)
class TouristProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'country_of_origin', 'adventure_level',
                    'preferred_currency', 'spice_tolerance')
    list_filter = ('adventure_level', 'preferred_experience', 'preferred_currency')
    search_fields = ('user__username', 'country_of_origin')


@admin.register(VendorProfile)
class VendorProfileAdmin(admin.ModelAdmin):
    list_display = ('business_name', 'user', 'contact_phone',
                    'is_verified', 'created_at')
    list_filter = ('is_verified',)
    search_fields = ('business_name', 'user__username')
