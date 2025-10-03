from django.core.management.base import BaseCommand
from django.db import transaction

from observation.models import Species
from university.models import MultipleChoiceQuestion


class Command(BaseCommand):
    help = (
        'Deletes all saved descriptions from every species and removes any '
        'related multiple choice quiz questions.'
    )

    def handle(self, *args, **options):
        with transaction.atomic():
            species_count = Species.objects.count()
            updated_species = Species.objects.update(descriptions=[])

            deleted_questions, _ = MultipleChoiceQuestion.objects.all().delete()

        self.stdout.write(
            self.style.SUCCESS(
                'Cleared descriptions for '
                f"{updated_species} of {species_count} species and deleted "
                f"{deleted_questions} related quiz question(s)."
            )
        )
