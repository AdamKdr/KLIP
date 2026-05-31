from django.core.management.base import BaseCommand
from challenges.models import Challenge

PRESETS = [
    # FITNESS
    ('Do 20 pushups without stopping', 'fitness', 'medium'),
    ('Hold a plank for 60 seconds', 'fitness', 'easy'),
    ('Do 50 jumping jacks', 'fitness', 'easy'),
    ('Do 10 burpees as fast as possible', 'fitness', 'hard'),
    ('Wall sit for 90 seconds', 'fitness', 'medium'),
    ('Do 30 squats in under a minute', 'fitness', 'medium'),
    # CREATIVITY
    ('Draw a portrait in under 60 seconds', 'creativity', 'medium'),
    ('Write a haiku about your day', 'creativity', 'easy'),
    ('Create a sculpture with whatever is around you', 'creativity', 'easy'),
    ('Freestyle rap for 30 seconds', 'creativity', 'hard'),
    ('Take the most creative selfie possible', 'creativity', 'easy'),
    # SOCIAL
    ('Give a genuine compliment to 3 strangers', 'social', 'hard'),
    ('Call someone you haven\'t spoken to in months', 'social', 'medium'),
    ('Start a conversation with someone new today', 'social', 'medium'),
    # COOKING
    ('Make a meal using only 3 ingredients', 'cooking', 'medium'),
    ('Cook something you\'ve never made before', 'cooking', 'hard'),
    ('Make a smoothie in under 2 minutes', 'cooking', 'easy'),
    ('Plate a dish as beautifully as a restaurant', 'cooking', 'medium'),
    # LEARNING
    ('Learn 5 words in a new language', 'learning', 'easy'),
    ('Explain a complex topic in under 60 seconds', 'learning', 'medium'),
    ('Read for 20 minutes straight with no phone', 'learning', 'easy'),
    ('Solve 5 math problems from memory', 'learning', 'medium'),
    # HUMOR
    ('Tell a joke and keep a straight face', 'humor', 'easy'),
    ('Do your best impression of a celebrity', 'humor', 'medium'),
    ('Narrate your morning routine dramatically', 'humor', 'easy'),
    # OUTDOORS
    ('Spend 10 minutes outside with no phone', 'outdoors', 'easy'),
    ('Find 5 different types of leaves', 'outdoors', 'easy'),
    ('Take a photo that captures something beautiful outside', 'outdoors', 'easy'),
    ('Walk somewhere new you\'ve never been', 'outdoors', 'medium'),
]

class Command(BaseCommand):
    help = 'Seed the database with preset challenges'

    def handle(self, *args, **kwargs):
        created = 0
        for title, category, difficulty in PRESETS:
            _, was_created = Challenge.objects.get_or_create(
                title=title,
                defaults={'category': category, 'difficulty': difficulty, 'source': 'preset', 'is_active': True}
            )
            if was_created:
                created += 1
        self.stdout.write(self.style.SUCCESS(f'Seeded {created} challenges ({len(PRESETS) - created} already existed)'))
