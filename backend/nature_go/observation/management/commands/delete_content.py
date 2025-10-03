from django.core.management.base import BaseCommand, CommandError
from observation.models import Species
from university.models import MultipleChoiceQuestion


class Command(BaseCommand):
    help = "Deletes stored species content based on the provided flags."

    def add_arguments(self, parser):
        parser.add_argument(
            "--illustrations",
            action="store_true",
            help="Delete stored illustrations for all species.",
        )
        parser.add_argument(
            "--illustrations-transparent",
            action="store_true",
            help="Delete stored transparent illustrations for all species.",
        )
        parser.add_argument(
            "--descriptions",
            action="store_true",
            help="Delete stored textual descriptions and audio descriptions for all species.",
        )
        parser.add_argument(
            "--questions",
            action="store_true",
            help="Delete all generated quiz questions.",
        )
        parser.add_argument(
            "--all",
            action="store_true",
            help="Delete every supported content type (illustrations, transparent illustrations, descriptions, audio descriptions, and quiz questions).",
        )

    def handle(self, *args, **options):
        delete_all = options["all"]
        delete_illustrations = options["illustrations"]
        delete_illustrations_transparent = options["illustrations_transparent"]
        delete_descriptions = options["descriptions"]
        delete_questions = options["questions"]

        if delete_all:
            delete_illustrations = True
            delete_illustrations_transparent = True
            delete_descriptions = True
            delete_questions = True

        if not any([delete_illustrations, delete_illustrations_transparent, delete_descriptions, delete_questions]):
            raise CommandError("No content types specified. Use --help to see available options.")

        illustrations_deleted = 0
        transparent_deleted = 0
        descriptions_cleared = 0
        audio_deleted = 0

        for species in Species.objects.all():
            species_modified = False

            if delete_illustrations and species.illustration:
                species.illustration.delete(save=False)
                species.illustration = None
                illustrations_deleted += 1
                species_modified = True
                self.stdout.write(self.style.SUCCESS(f"Deleted illustration for {species}."))

            if delete_illustrations_transparent and species.illustration_transparent:
                species.illustration_transparent.delete(save=False)
                species.illustration_transparent = None
                transparent_deleted += 1
                species_modified = True
                self.stdout.write(self.style.SUCCESS(f"Deleted transparent illustration for {species}."))

            if delete_descriptions:
                descriptions_removed = False
                audio_removed = False

                if species.descriptions:
                    species.descriptions = []
                    descriptions_cleared += 1
                    species_modified = True
                    descriptions_removed = True

                if species.audio_description:
                    species.audio_description.delete(save=False)
                    species.audio_description = None
                    audio_deleted += 1
                    species_modified = True
                    audio_removed = True

                if descriptions_removed:
                    self.stdout.write(self.style.SUCCESS(f"Cleared descriptions for {species}."))
                if audio_removed:
                    self.stdout.write(self.style.SUCCESS(f"Deleted audio description for {species}."))

            if species_modified:
                species.save()

        questions_deleted = 0
        if delete_questions:
            questions_deleted, _ = MultipleChoiceQuestion.objects.all().delete()
            if questions_deleted:
                self.stdout.write(self.style.SUCCESS(f"Deleted {questions_deleted} quiz questions."))
            else:
                self.stdout.write("No quiz questions found to delete.")

        summary_lines = ["Deletion summary:"]
        summary_lines.append(f"  Illustrations deleted: {illustrations_deleted}")
        summary_lines.append(f"  Transparent illustrations deleted: {transparent_deleted}")
        summary_lines.append(f"  Descriptions cleared: {descriptions_cleared}")
        summary_lines.append(f"  Audio descriptions deleted: {audio_deleted}")
        summary_lines.append(f"  Quiz questions deleted: {questions_deleted}")
        self.stdout.write("\n".join(summary_lines))
