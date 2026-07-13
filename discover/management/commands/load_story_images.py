"""
Management command to load food story images from generated assets.
"""
import os
import shutil

from django.conf import settings
from django.core.management.base import BaseCommand
from discover.models import FoodStory


# Map FoodStory PKs to generated image filename prefixes
STORY_IMAGES = {
    1: 'story_chicken_rice',       # The Chicken Rice Wars
    2: 'story_murtabak',           # Over a Century of Murtabak
    3: 'story_michelin',           # The World's Cheapest Michelin Meal
    4: 'story_satay',              # The Art of Satay
    5: 'story_kaya_toast',         # Kaya Toast & Kopi
    6: 'story_laksa',              # Laksa: The Spicy Coconut Broth
    7: 'story_nasi_lemak',         # Nasi Lemak: The National Breakfast
    8: 'story_chilli_crab',        # Chilli Crab: Messy but Worth It
    9: 'story_rojak',              # Rojak: The Eclectic Salad
    10: 'story_kway_chap',         # Kway Chap: Nose-to-Tail Dining
    11: 'story_durian',            # Durian: The King of Fruits
}

GENERATED_DIR = os.path.join(
    os.path.expanduser('~'),
    '.gemini', 'antigravity-ide', 'brain',
    'f850c262-b120-4789-88a6-911d447deb9a',
)


class Command(BaseCommand):
    help = 'Load generated food story images into the database'

    def handle(self, *args, **options):
        media_dir = os.path.join(settings.MEDIA_ROOT, 'food_stories')
        os.makedirs(media_dir, exist_ok=True)

        loaded = 0
        for story_pk, prefix in STORY_IMAGES.items():
            try:
                story = FoodStory.objects.get(pk=story_pk)
            except FoodStory.DoesNotExist:
                self.stderr.write(f'FoodStory PK {story_pk} not found, skipping.')
                continue

            # Find the generated file
            source_file = None
            for f in os.listdir(GENERATED_DIR):
                if f.startswith(prefix) and f.endswith('.png'):
                    source_file = os.path.join(GENERATED_DIR, f)
                    break

            if not source_file:
                self.stderr.write(f'Image for "{story.title}" not found (prefix: {prefix})')
                continue

            # Copy to media/food_stories/
            dest_filename = f'{prefix}.png'
            dest_path = os.path.join(media_dir, dest_filename)
            shutil.copy2(source_file, dest_path)

            # Update FoodStory record
            story.image = f'food_stories/{dest_filename}'
            story.save()

            loaded += 1
            self.stdout.write(self.style.SUCCESS(
                f'OK {story.title} -> {dest_filename}'
            ))

        self.stdout.write(self.style.SUCCESS(
            f'\nDone! Loaded {loaded} food story images.'
        ))
