from django.core.management import BaseCommand
from django.db import models
from observation.models import Species


class Command(BaseCommand):
    help = 'Deletes all saved illustration and illustration_transparent images from all Species'

    def add_arguments(self, parser):
        parser.add_argument(
            '--confirm',
            action='store_true',
            help='Skip confirmation prompt and delete immediately',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be deleted without actually deleting',
        )

    def handle(self, *args, **options):
        # Get all species that have illustrations
        species_with_illustrations = Species.objects.filter(
            models.Q(illustration__isnull=False) | 
            models.Q(illustration_transparent__isnull=False)
        ).exclude(
            models.Q(illustration='') & 
            models.Q(illustration_transparent='')
        )

        count = species_with_illustrations.count()
        
        if count == 0:
            self.stdout.write(self.style.SUCCESS('No illustrations found to delete.'))
            return

        # Count illustrations by type for detailed reporting
        illustration_count = species_with_illustrations.exclude(illustration='').count()
        illustration_transparent_count = species_with_illustrations.exclude(illustration_transparent='').count()

        self.stdout.write(f'Found {count} species with illustrations:')
        self.stdout.write(f'  - {illustration_count} with illustration images')
        self.stdout.write(f'  - {illustration_transparent_count} with illustration_transparent images')

        if options['dry_run']:
            self.stdout.write(self.style.WARNING('DRY RUN: No files will be deleted.'))
            for species in species_with_illustrations:
                if species.illustration:
                    self.stdout.write(f'  Would delete: {species.illustration.name}')
                if species.illustration_transparent:
                    self.stdout.write(f'  Would delete: {species.illustration_transparent.name}')
            return

        # Confirmation prompt unless --confirm is used
        if not options['confirm']:
            self.stdout.write(f'This will permanently delete all illustration files. Continue? [y/N]')
            response = input().lower()
            if response not in ['y', 'yes']:
                self.stdout.write('Operation cancelled.')
                return

        # Delete the illustrations
        deleted_count = 0
        for species in species_with_illustrations:
            if species.illustration:
                species.illustration.delete(save=False)
                deleted_count += 1
            if species.illustration_transparent:
                species.illustration_transparent.delete(save=False)
                deleted_count += 1
            species.save()

        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully deleted {deleted_count} illustration files from {count} species.'
            )
        )