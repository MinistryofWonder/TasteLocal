"""
Discovery engine for TasteLocal's "Discover Something New" feature.

Maps tourist profiles to discovery levels and filters venues accordingly,
respecting dietary requirements and spice tolerance.

Discovery Levels:
- Gateway: Familiar foods tourists will recognise (Chicken Rice, Satay)
- Deeper: More adventurous options (Laksa, Nasi Lemak, Chilli Crab)
- Insider: Cultural immersion experiences (Rojak, Kway Chap, Durian)
"""

from venues.models import Venue
from discover.models import FoodStory


LEVEL_MAP = {
    'adventurous': 'insider',
    'curious': 'deeper',
    'conservative': 'gateway',
}

LEVEL_META = {
    'gateway': {
        'title': 'Gateway Foods',
        'subtitle': 'Familiar Concepts — Easy Entry',
        'description': 'Start your Singapore food journey with dishes that feel familiar. '
                       'These are the crowd-pleasers — internationally loved flavours '
                       'that every visitor should try.',
        'icon': '🌟',
        'color': '#2a9d8f',
    },
    'deeper': {
        'title': 'Going Deeper',
        'subtitle': 'More Adventurous — Expand Your Palate',
        'description': 'Ready for more? These dishes are beloved by locals and offer '
                       'a richer taste of Singapore\'s multicultural food heritage. '
                       'Expect bolder flavours and unfamiliar ingredients.',
        'icon': '🔥',
        'color': '#e9c46a',
    },
    'insider': {
        'title': 'Insider Experience',
        'subtitle': 'Cultural Immersion — Like a Local',
        'description': 'This is where food becomes culture. These experiences are '
                       'what Singaporeans themselves are passionate about — dishes with '
                       'unusual textures, acquired tastes, and deep cultural significance.',
        'icon': '🏆',
        'color': '#e76f51',
    },
}


def get_recommended_level(tourist_profile):
    """
    Map tourist profile to their recommended starting discovery level.
    Returns the discovery level string.
    """
    return LEVEL_MAP.get(tourist_profile.adventure_level, 'gateway')


def get_discovery_venues(level, tourist_profile=None):
    """
    Get venues appropriate for a discovery level, respecting dietary needs.
    Returns a queryset of Venues that have food stories at the given level.
    """
    venues = Venue.objects.filter(
        food_stories__discovery_level=level,
        is_active=True,
    ).select_related('category').prefetch_related(
        'cuisine_types', 'dietary_tags', 'food_stories'
    ).distinct()

    if tourist_profile:
        # Filter by dietary requirements
        dietary_reqs = tourist_profile.dietary_requirements.all()
        if dietary_reqs.exists():
            # Only show venues that have ALL of the tourist's required dietary tags
            for tag in dietary_reqs:
                venues = venues.filter(dietary_tags=tag)

        # Filter by spice tolerance
        if tourist_profile.spice_tolerance < 3:
            # For low spice tolerance, exclude venues with high-spice signature items
            from venues.models import MenuItem
            high_spice_venues = MenuItem.objects.filter(
                spice_level__gt=tourist_profile.spice_tolerance,
                is_signature=True,
            ).values_list('venue_id', flat=True)
            venues = venues.exclude(pk__in=high_spice_venues)

    return venues


def get_discovery_stories(level):
    """Get food stories for a specific discovery level."""
    return FoodStory.objects.filter(
        discovery_level=level
    ).select_related('venue', 'cuisine_type')


def get_all_levels_summary():
    """
    Get summary data for all three discovery levels.
    Returns a list of dicts with level metadata and counts.
    """
    levels = []
    for level_key in ['gateway', 'deeper', 'insider']:
        meta = LEVEL_META[level_key]
        venue_count = Venue.objects.filter(
            food_stories__discovery_level=level_key,
            is_active=True,
        ).distinct().count()
        story_count = FoodStory.objects.filter(
            discovery_level=level_key
        ).count()

        levels.append({
            'key': level_key,
            'venue_count': venue_count,
            'story_count': story_count,
            **meta,
        })

    return levels
