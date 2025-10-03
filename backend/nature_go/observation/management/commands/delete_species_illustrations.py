from django.core.management import BaseCommand
from django.db.models import Q

from observation.models import Species


class Command(BaseCommand):
    help = (
        "Deletes all saved illustration and illustration_transparent files from "
        "every species."
    )

    def handle(self, *args, **options):
        species_with_images = Species.objects.filter(
            Q(illustration__isnull=False) & ~Q(illustration="")
            | Q(illustration_transparent__isnull=False)
            & ~Q(illustration_transparent="")
        )

        if not species_with_images.exists():
            self.stdout.write(
                self.style.SUCCESS("No species contain illustrations to delete.")
            )
            return

        illustration_deleted = 0
        transparent_deleted = 0

        for species in species_with_images:
            update_fields = []

            if species.illustration:
                species.illustration.delete(save=False)
                species.illustration = ""
                update_fields.append("illustration")
                illustration_deleted += 1

            if species.illustration_transparent:
                species.illustration_transparent.delete(save=False)
                species.illustration_transparent = ""
                update_fields.append("illustration_transparent")
                transparent_deleted += 1

            if update_fields:
                species.save(update_fields=update_fields)

        self.stdout.write(
            self.style.SUCCESS(
                "Deleted %d illustration and %d transparent illustration files."
                % (illustration_deleted, transparent_deleted)
            )
        )
