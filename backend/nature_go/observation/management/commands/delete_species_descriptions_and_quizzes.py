from django.core.management.base import BaseCommand
from observation.models import Species
from university.models import MultipleChoiceQuestion

class Command(BaseCommand):
    help = 'Deletes all saved descriptions and related quiz questions from all Species.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting the process...'))
        
        # Delete all multiple choice questions related to any species
        # This is more efficient than iterating through species
        num_questions, _ = MultipleChoiceQuestion.objects.all().delete()
        self.stdout.write(self.style.SUCCESS(f'Successfully deleted {num_questions} quiz questions.'))

        # Clear the descriptions for all species
        num_species = Species.objects.update(descriptions=[])
        self.stdout.write(self.style.SUCCESS(f'Successfully cleared descriptions for {num_species} species.'))

        self.stdout.write(self.style.SUCCESS('Process finished successfully.'))