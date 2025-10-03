from django.core.management.base import BaseCommand
from observation.models import Species
from university.models import MultipleChoiceQuestion


class Command(BaseCommand):
    help = 'Deletes specified content types from all Species objects.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--illustrations',
            action='store_true',
            help='Delete illustration files (not transparent versions).'
        )
        parser.add_argument(
            '--illustrations-transparent',
            action='store_true',
            help='Delete transparent illustration files.'
        )
        parser.add_argument(
            '--descriptions',
            action='store_true',
            help='Delete descriptions and audio descriptions.'
        )
        parser.add_argument(
            '--questions',
            action='store_true',
            help='Delete quiz questions.'
        )
        parser.add_argument(
            '--all',
            action='store_true',
            help='Delete all content types.'
        )

    def handle(self, *args, **options):
        # If --all is specified, enable all options
        if options['all']:
            options['illustrations'] = True
            options['illustrations_transparent'] = True
            options['descriptions'] = True
            options['questions'] = True

        # If no specific content type is requested, show help
        if not any([options['illustrations'], options['illustrations_transparent'], 
                   options['descriptions'], options['questions']]):
            self.stdout.write(self.style.WARNING(
                "No content type specified. Use --help to see available options."
            ))
            return

        # Track counts
        illustrations_deleted = 0
        illustrations_transparent_deleted = 0
        descriptions_deleted = 0
        audio_descriptions_deleted = 0
        questions_deleted = 0

        # Delete illustrations
        if options['illustrations'] or options['illustrations_transparent']:
            species_list = Species.objects.all()
            for species in species_list:
                if options['illustrations'] and species.illustration:
                    species.illustration.delete(save=False)
                    illustrations_deleted += 1
                    self.stdout.write(self.style.SUCCESS(
                        f"Deleted illustration for {species}"
                    ))
                
                if options['illustrations_transparent'] and species.illustration_transparent:
                    species.illustration_transparent.delete(save=False)
                    illustrations_transparent_deleted += 1
                    self.stdout.write(self.style.SUCCESS(
                        f"Deleted transparent illustration for {species}"
                    ))
                
                # Only save if we actually deleted something
                if ((options['illustrations'] and species.illustration) or 
                    (options['illustrations_transparent'] and species.illustration_transparent)):
                    species.save()

        # Delete descriptions
        if options['descriptions']:
            for species in Species.objects.exclude(descriptions=[]):
                species.descriptions = []
                if species.audio_description:
                    species.audio_description.delete(save=False)
                    audio_descriptions_deleted += 1
                species.save()
                descriptions_deleted += 1
                self.stdout.write(self.style.SUCCESS(
                    f"Deleted descriptions for {species}"
                ))

        # Delete quiz questions
        if options['questions']:
            questions_deleted = MultipleChoiceQuestion.objects.count()
            MultipleChoiceQuestion.objects.all().delete()
            self.stdout.write(self.style.SUCCESS(
                f"Deleted {questions_deleted} quiz questions"
            ))

        # Summary
        self.stdout.write(self.style.SUCCESS("\nDeletion complete!"))
        if options['illustrations']:
            self.stdout.write(f"  Illustrations deleted: {illustrations_deleted}")
        if options['illustrations_transparent']:
            self.stdout.write(f"  Transparent illustrations deleted: {illustrations_transparent_deleted}")
        if options['descriptions']:
            self.stdout.write(f"  Descriptions deleted: {descriptions_deleted}")
            self.stdout.write(f"  Audio descriptions deleted: {audio_descriptions_deleted}")
        if options['questions']:
            self.stdout.write(f"  Quiz questions deleted: {questions_deleted}")