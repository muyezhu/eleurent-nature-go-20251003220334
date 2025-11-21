from django.core.management.base import BaseCommand
from django.db.models import Q
from observation.models import Species


class Command(BaseCommand):
    help = "Deletes all saved illustrations from all Species."

    def handle(self, *args, **options):
        species_with_illustrations = Species.objects.filter(
            ~Q(illustration="") | ~Q(illustration_transparent="")
        )
        count = species_with_illustrations.count()

        if count == 0:
            self.stdout.write(self.style.SUCCESS("No illustrations to delete."))
            return

        self.stdout.write(
            f"Will delete illustrations for {count} species. Continue? [Y/n]"
        )
        yes = set(["yes", "y", "Y", ""])
        if input().lower() not in yes:
            return False

        for species in species_with_illustrations:
            if species.illustration:
                species.illustration.delete(save=False)
            if species.illustration_transparent:
                species.illustration_transparent.delete(save=False)
            species.save()

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully deleted illustrations for {count} species."
            )
        )
