from django.core.management.base import BaseCommand
from observation.models import Species
from university.models import MultipleChoiceQuestion

class Command(BaseCommand):
    help = 'Deletes specified content from all Species objects.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--illustrations',
            action='store_true',
            help='Delete illustrations.'
        )
        parser.add_argument(
            '--illustrations-transparent',
            action='store_true',
            help='Delete transparent illustrations.'
        )
        parser.add_argument(
            '--descriptions',
            action='store_true',
            help='Delete descriptions.'
        )
        parser.add_argument(
            '--questions',
            action='store_true',
            help='Delete quiz questions.'
        )

    def handle(self, *args, **options):
        del_illustrations = options['illustrations']
        del_illustrations_transparent = options['illustrations_transparent']
        del_descriptions = options['descriptions']
        del_questions = options['questions']

        # If no specific content type is requested, delete all.
        if not any([del_illustrations, del_illustrations_transparent, del_descriptions, del_questions]):
            del_illustrations = True
            del_illustrations_transparent = True
            del_descriptions = True
            del_questions = True

        if del_illustrations or del_illustrations_transparent:
            species_list = Species.objects.all()
            for species in species_list:
                if del_illustrations and species.illustration:
                    species.illustration.delete(save=False)
                    self.stdout.write(self.style.SUCCESS(f"Deleted illustration for {species}"))
                if del_illustrations_transparent and species.illustration_transparent:
                    species.illustration_transparent.delete(save=False)
                    self.stdout.write(self.style.SUCCESS(f"Deleted illustration_transparent for {species}"))
                species.save()
        
        if del_descriptions:
            for species in Species.objects.exclude(descriptions=[]):
                species.descriptions = []
                species.audio_description.delete(save=False)
                species.save()
            self.stdout.write(self.style.SUCCESS('Successfully deleted all species descriptions.'))

        if del_questions:
            MultipleChoiceQuestion.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('Successfully deleted all quiz questions.'))

        self.stdout.write(self.style.SUCCESS("Content deletion complete!"))