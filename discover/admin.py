"""Admin configuration for discover app."""

from django.contrib import admin
from .models import FoodStory


@admin.register(FoodStory)
class FoodStoryAdmin(admin.ModelAdmin):
    list_display = ('title', 'venue', 'discovery_level', 'cuisine_type',
                    'created_at')
    list_filter = ('discovery_level', 'cuisine_type')
    search_fields = ('title', 'content', 'did_you_know')
