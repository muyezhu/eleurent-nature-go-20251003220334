from django.core.management import BaseCommand
from observation.models import Species
from university.models import MultipleChoiceQuestion
from django.db.models import Count


class Command(BaseCommand):
    help = 'Deletes all saved descriptions and related quiz questions from all Species'

    def add_arguments(self, parser):
        parser.add_argument(
            '--descriptions-only',
            action='store_true',
            help='Delete only descriptions, not quiz questions'
        )
        parser.add_argument(
            '--questions-only',
            action='store_true',
            help='Delete only quiz questions, not descriptions'
        )
        parser.add_argument(
            '--no-confirm',
            action='store_true',
            help='Skip confirmation prompt'
        )

    def handle(self, *args, **options):
        descriptions_only = options.get('descriptions_only', False)
        questions_only = options.get('questions_only', False)
        no_confirm = options.get('no_confirm', False)

        # If both flags are set, it's an error
        if descriptions_only and questions_only:
            self.stdout.write(self.style.ERROR(
                'Cannot use --descriptions-only and --questions-only at the same time'
            ))
            return

        # Count what we're going to delete
        species_with_descriptions = Species.objects.exclude(descriptions=[]).count()
        total_questions = MultipleChoiceQuestion.objects.count()
        
        # Build deletion summary
        delete_summary = []
        if not questions_only:
            delete_summary.append(f'{species_with_descriptions} species with descriptions')
        if not descriptions_only:
            delete_summary.append(f'{total_questions} quiz questions')

        if not delete_summary:
            self.stdout.write(self.style.WARNING('Nothing to delete'))
            return

        # Show what will be deleted
        self.stdout.write(self.style.WARNING('This will delete:'))
        for item in delete_summary:
            self.stdout.write(f'  - {item}')

        # Confirm with user
        if not no_confirm:
            self.stdout.write('\nAre you sure you want to continue? This action cannot be undone! [y/N]')
            yes = set(['yes', 'y'])
            if input().lower() not in yes:
                self.stdout.write(self.style.WARNING('Operation cancelled'))
                return

        # Perform deletions
        deleted_descriptions = 0
        deleted_questions = 0

        # Delete descriptions
        if not questions_only:
            self.stdout.write('\nDeleting descriptions...')
            for species in Species.objects.exclude(descriptions=[]):
                species.descriptions = []
                species.save()
                deleted_descriptions += 1
                if deleted_descriptions % 100 == 0:
                    self.stdout.write(f'  Processed {deleted_descriptions} species...')

        # Delete quiz questions
        if not descriptions_only:
            self.stdout.write('\nDeleting quiz questions...')
            deleted_questions, _ = MultipleChoiceQuestion.objects.all().delete()

        # Show results
        self.stdout.write(self.style.SUCCESS('\nDeletion complete:'))
        if not questions_only:
            self.stdout.write(self.style.SUCCESS(
                f'  - Cleared descriptions from {deleted_descriptions} species'
            ))
        if not descriptions_only:
            self.stdout.write(self.style.SUCCESS(
                f'  - Deleted {deleted_questions} quiz questions'
            ))