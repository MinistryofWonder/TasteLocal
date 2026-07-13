"""
Discover views for TasteLocal platform.

Implements the 'Discover Something New' progressive food discovery engine
with three discovery levels: Gateway → Deeper → Insider.
"""

from django.shortcuts import get_object_or_404, render

from .discovery_engine import (
    LEVEL_META,
    get_all_levels_summary,
    get_discovery_stories,
    get_discovery_venues,
    get_recommended_level,
)
from .models import FoodStory


def discover_home(request):
    """
    Discovery landing page showing all three discovery levels.
    If user is logged in and has a tourist profile, highlights their recommended level.
    """
    levels = get_all_levels_summary()
    recommended = None

    if request.user.is_authenticated and hasattr(request.user, 'tourist_profile'):
        try:
            profile = request.user.tourist_profile
            recommended = get_recommended_level(profile)
        except Exception:
            pass

    context = {
        'levels': levels,
        'recommended': recommended,
    }
    return render(request, 'discover/discover_home.html', context)


def discover_level(request, level):
    """Venues and stories for a specific discovery level."""
    if level not in LEVEL_META:
        from django.http import Http404
        raise Http404("Invalid discovery level.")

    meta = LEVEL_META[level]

    # Get tourist profile if available for dietary filtering
    tourist_profile = None
    if request.user.is_authenticated and hasattr(request.user, 'tourist_profile'):
        try:
            tourist_profile = request.user.tourist_profile
        except Exception:
            pass

    venues = get_discovery_venues(level, tourist_profile)
    stories = get_discovery_stories(level)

    context = {
        'level': level,
        'meta': meta,
        'venues': venues,
        'stories': stories,
    }
    return render(request, 'discover/discover_level.html', context)


def food_story_detail(request, pk):
    """Full cultural food story page."""
    story = get_object_or_404(
        FoodStory.objects.select_related('venue', 'cuisine_type'),
        pk=pk,
    )

    # Get related stories at the same discovery level
    related_stories = FoodStory.objects.filter(
        discovery_level=story.discovery_level,
    ).exclude(pk=story.pk).select_related('venue')[:3]

    context = {
        'story': story,
        'related_stories': related_stories,
        'level_meta': LEVEL_META.get(story.discovery_level, {}),
    }
    return render(request, 'discover/food_story_detail.html', context)
