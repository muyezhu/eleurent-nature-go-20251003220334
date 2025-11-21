from io import StringIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase
from django.utils.termcolors import colorize
from observation.models import Species
from unittest.mock import patch


class DeleteIllustrationsTests(TestCase):
    def call_command(self, input="y", *args, **kwargs):
        out = StringIO()
        with patch("builtins.input", return_value=input):
            call_command(
                "delete_illustrations",
                *args,
                stdout=out,
                stderr=StringIO(),
                **kwargs,
            )
        return out.getvalue()

    def test_confirmation_prompt_no(self):
        image_bytes = (
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
            b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc`\x00\x00"
            b"\x00\x02\x00\x01\xe2!\xbc\x33\x00\x00\x00\x00IEND\xaeB`\x82"
        )
        sample_illustration = SimpleUploadedFile(
            "test.png", image_bytes, content_type="image/png"
        )
        species_with_illustration = Species.objects.create(
            illustration=sample_illustration
        )

        out = self.call_command(no_color=True, input="n")
        species_with_illustration.refresh_from_db()
        self.assertEqual(
            out, "Will delete illustrations for 1 species. Continue? [Y/n]\n"
        )
        self.assertNotEqual(species_with_illustration.illustration, "")

    def test_delete_empty_db(self):
        out = self.call_command(no_color=True)
        self.assertEqual(out, "No illustrations to delete.\n")

    def test_delete_none(self):
        species_without_illustration = Species.objects.create()

        out = self.call_command(no_color=True)
        self.assertEqual(out, "No illustrations to delete.\n")
        self.assertEqual(species_without_illustration.illustration, "")

    def test_delete_single(self):
        image_bytes = (
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
            b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc`\x00\x00"
            b"\x00\x02\x00\x01\xe2!\xbc\x33\x00\x00\x00\x00IEND\xaeB`\x82"
        )
        sample_illustration = SimpleUploadedFile(
            "test.png", image_bytes, content_type="image/png"
        )
        species_with_illustration = Species.objects.create(
            illustration=sample_illustration
        )

        out = self.call_command(no_color=True)
        species_with_illustration.refresh_from_db()
        self.assertEqual(
            out,
            "Will delete illustrations for 1 species. Continue? [Y/n]\nSuccessfully deleted illustrations for 1 species.\n",
        )
        self.assertEqual(species_with_illustration.illustration, "")

    def test_delete_multiple(self):
        image_bytes = (
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
            b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc`\x00\x00"
            b"\x00\x02\x00\x01\xe2!\xbc\x33\x00\x00\x00\x00IEND\xaeB`\x82"
        )
        species_list = []

        for i in range(10):
            sample_illustration = SimpleUploadedFile(
                f"test{i}.png", image_bytes, content_type="image/png"
            )
            species_list.append(
                Species.objects.create(
                    scientificNameWithoutAuthor=f"{i}", illustration=sample_illustration
                )
            )

        out = self.call_command(no_color=True)
        self.assertEqual(
            out,
            "Will delete illustrations for 10 species. Continue? [Y/n]\nSuccessfully deleted illustrations for 10 species.\n",
        )

        for s in species_list:
            s.refresh_from_db()
            self.assertEqual(s.illustration, "")

    def test_delete_single_transparent(self):
        image_bytes = (
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
            b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc`\x00\x00"
            b"\x00\x02\x00\x01\xe2!\xbc\x33\x00\x00\x00\x00IEND\xaeB`\x82"
        )
        sample_illustration = SimpleUploadedFile(
            "test.png", image_bytes, content_type="image/png"
        )
        species_with_illustration = Species.objects.create(
            illustration_transparent=sample_illustration
        )

        out = self.call_command(no_color=True)
        species_with_illustration.refresh_from_db()
        self.assertEqual(
            out,
            "Will delete illustrations for 1 species. Continue? [Y/n]\nSuccessfully deleted illustrations for 1 species.\n",
        )
        self.assertEqual(species_with_illustration.illustration_transparent, "")

    def test_delete_multiple_transparent(self):
        image_bytes = (
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
            b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc`\x00\x00"
            b"\x00\x02\x00\x01\xe2!\xbc\x33\x00\x00\x00\x00IEND\xaeB`\x82"
        )
        species_list = []

        for i in range(10):
            sample_illustration = SimpleUploadedFile(
                f"test{i}.png", image_bytes, content_type="image/png"
            )
            species_list.append(
                Species.objects.create(
                    scientificNameWithoutAuthor=f"{i}",
                    illustration_transparent=sample_illustration,
                )
            )

        out = self.call_command(no_color=True)
        self.assertEqual(
            out,
            "Will delete illustrations for 10 species. Continue? [Y/n]\nSuccessfully deleted illustrations for 10 species.\n",
        )

        for s in species_list:
            s.refresh_from_db()
            self.assertEqual(s.illustration_transparent, "")

    def test_delete_multiple_mixed(self):
        image_bytes = (
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
            b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc`\x00\x00"
            b"\x00\x02\x00\x01\xe2!\xbc\x33\x00\x00\x00\x00IEND\xaeB`\x82"
        )
        species_list = []

        for i in range(10):
            sample_illustration = SimpleUploadedFile(
                f"test{i}.png", image_bytes, content_type="image/png"
            )
            if i % 2 == 0:
                species_list.append(
                    Species.objects.create(
                        scientificNameWithoutAuthor=f"{i}",
                        illustration=sample_illustration,
                    )
                )
            else:
                species_list.append(
                    Species.objects.create(scientificNameWithoutAuthor=f"{i}")
                )

        out = self.call_command(no_color=True)
        self.assertEqual(
            out,
            "Will delete illustrations for 5 species. Continue? [Y/n]\nSuccessfully deleted illustrations for 5 species.\n",
        )

        for s in species_list:
            s.refresh_from_db()
            self.assertEqual(s.illustration, "")
