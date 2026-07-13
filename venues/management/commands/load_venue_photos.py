"""
Management command to load venue photos from the generated image assets.
"""
import os
import shutil

from django.conf import settings
from django.core.management.base import BaseCommand
from venues.models import Venue, VenuePhoto


# Map venue PKs to their generated image filenames and captions
VENUE_PHOTOS = {
    1: {
        'caption': 'Silky smooth Hainanese chicken rice with trio of sauces',
        'filename': 'venue_tian_tian',
    },
    2: {
        'caption': 'Rich and spicy Katong Laksa in coconut curry broth',
        'filename': 'venue_katong_laksa',
    },
    3: {
        'caption': 'Crispy golden mutton murtabak with curry dipping sauce',
        'filename': 'venue_zam_zam',
    },
    4: {
        'caption': 'Peppery Teochew-style bak kut teh with pork ribs',
        'filename': 'venue_song_fa',
    },
    5: {
        'caption': 'Premium nasi lemak set with crispy fried chicken',
        'filename': 'venue_coconut_club',
    },
    6: {
        'caption': 'Walking food tour through historic Chinatown',
        'filename': 'venue_chinatown_tour',
    },
    7: {
        'caption': 'Hands-on Peranakan cooking class in a Katong shophouse',
        'filename': 'venue_peranakan_class',
    },
    8: {
        'caption': 'Michelin-starred soya sauce chicken with glossy glaze',
        'filename': 'venue_liao_fan',
    },
}

# Directory where generate_image saves its output
GENERATED_DIR = os.path.join(
    os.path.expanduser('~'),
    '.gemini', 'antigravity-ide', 'brain',
    'f850c262-b120-4789-88a6-911d447deb9a',
)


class Command(BaseCommand):
    help = 'Load generated venue photos into the database'

    def handle(self, *args, **options):
        media_venues_dir = os.path.join(settings.MEDIA_ROOT, 'venues')
        os.makedirs(media_venues_dir, exist_ok=True)

        loaded = 0
        for venue_pk, photo_info in VENUE_PHOTOS.items():
            try:
                venue = Venue.objects.get(pk=venue_pk)
            except Venue.DoesNotExist:
                self.stderr.write(f'Venue PK {venue_pk} not found, skipping.')
                continue

            # Find the generated file (has a timestamp suffix)
            prefix = photo_info['filename']
            source_file = None
            for f in os.listdir(GENERATED_DIR):
                if f.startswith(prefix) and f.endswith('.png'):
                    source_file = os.path.join(GENERATED_DIR, f)
                    break

            if not source_file:
                self.stderr.write(f'Image for "{venue.name}" not found (prefix: {prefix})')
                continue

            # Copy to media/venues/
            dest_filename = f'{venue.slug}.png'
            dest_path = os.path.join(media_venues_dir, dest_filename)
            shutil.copy2(source_file, dest_path)

            # Delete old photos for this venue to avoid duplicates
            VenuePhoto.objects.filter(venue=venue).delete()

            # Create new VenuePhoto record
            VenuePhoto.objects.create(
                venue=venue,
                image=f'venues/{dest_filename}',
                caption=photo_info['caption'],
                is_primary=True,
            )

            loaded += 1
            self.stdout.write(self.style.SUCCESS(
                f'OK {venue.name} -> {dest_filename}'
            ))

        self.stdout.write(self.style.SUCCESS(
            f'\nDone! Loaded {loaded} venue photos.'
        ))
