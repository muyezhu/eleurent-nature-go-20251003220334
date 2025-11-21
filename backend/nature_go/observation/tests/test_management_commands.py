from io import StringIO
import os
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase
from django.contrib.auth.models import User
from observation.models import Species, Observation
from university.models import MultipleChoiceQuestion
from unittest.mock import patch, call
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.files.base import ContentFile
from PIL import Image
from io import BytesIO

# Import original functions for use with 'wraps'
from generation.illustration_generation import generate_illustration as original_generate_illustration
from generation.illustration_generation import generate_illustration_transparent as original_generate_illustration_transparent
from generation.illustration_generation import remove_background_by_pixel

class DeleteContentCommandTest(TestCase):
    def setUp(self):
        self.species = Species.objects.create(
            scientificNameWithoutAuthor="Test Species Delete",
            type=Species.PLANT_TYPE,
            descriptions=[{"text": "A description"}],
        )
        # Create dummy files and attach them
        self.species.illustration.save("test_illustration.jpg", ContentFile(b"illustration content"))
        self.species.illustration_transparent.save("test_illustration_transparent.png", ContentFile(b"transparent content"))
        
        self.illustration_path = self.species.illustration.path
        self.illustration_transparent_path = self.species.illustration_transparent.path

        MultipleChoiceQuestion.objects.create(
            species=self.species,
            question="A test question?",
            choices=["A", "B"],
            correct_choice=0
        )

    def tearDown(self):
        # Clean up files if they exist
        if os.path.exists(self.illustration_path):
            os.remove(self.illustration_path)
        if os.path.exists(self.illustration_transparent_path):
            os.remove(self.illustration_transparent_path)

    def test_delete_nothing_raises_error(self):
        with self.assertRaises(CommandError):
            call_command('delete_content')

    def test_delete_illustrations(self):
        call_command('delete_content', '--illustration')
        self.species.refresh_from_db()
        self.assertFalse(self.species.illustration)
        self.assertFalse(os.path.exists(self.illustration_path))
        # Ensure other content is not deleted
        self.assertTrue(self.species.illustration_transparent)
        self.assertTrue(os.path.exists(self.illustration_transparent_path))
        self.assertNotEqual(self.species.descriptions, [])
        self.assertTrue(MultipleChoiceQuestion.objects.filter(species=self.species).exists())

    def test_delete_illustrations_transparent(self):
        call_command('delete_content', '--illustration-transparent')
        self.species.refresh_from_db()
        self.assertFalse(self.species.illustration_transparent)
        self.assertFalse(os.path.exists(self.illustration_transparent_path))
        # Ensure other content is not deleted
        self.assertTrue(self.species.illustration)
        self.assertTrue(os.path.exists(self.illustration_path))
        
    def test_delete_descriptions(self):
        call_command('delete_content', '--descriptions')
        self.species.refresh_from_db()
        self.assertEqual(self.species.descriptions, [])
        # Ensure other content is not deleted
        self.assertTrue(self.species.illustration)
        
    def test_delete_questions(self):
        call_command('delete_content', '--questions')
        self.assertFalse(MultipleChoiceQuestion.objects.filter(species=self.species).exists())
        # Ensure other content is not deleted
        self.species.refresh_from_db()
        self.assertTrue(self.species.illustration)

    def test_delete_all(self):
        call_command('delete_content', '--all')
        self.species.refresh_from_db()
        self.assertFalse(self.species.illustration)
        self.assertFalse(self.species.illustration_transparent)
        self.assertEqual(self.species.descriptions, [])
        self.assertFalse(MultipleChoiceQuestion.objects.filter(species=self.species).exists())
        self.assertFalse(os.path.exists(self.illustration_path))
        self.assertFalse(os.path.exists(self.illustration_transparent_path))


class GenerateContentCommandTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password')
        self.species1 = Species.objects.create(
            scientificNameWithoutAuthor='Speciesus testus1',
            commonNames=['Test Species 1'],
            type=Species.PLANT_TYPE,
        )
        self.species2 = Species.objects.create(
            scientificNameWithoutAuthor='Speciesus testus2',
            commonNames=['Test Species 2'],
            type=Species.BIRD_TYPE,
            descriptions=['Existing description'],
        )
        image_pil = Image.new('RGBA', (10, 10), (0, 0, 0, 0))
        byte_io = BytesIO()
        image_pil.save(byte_io, 'PNG')
        self.valid_png_bytes = byte_io.getvalue()

        self.species2.illustration.save("species2_existing.png", ContentFile(self.valid_png_bytes), save=True)

        self.species3 = Species.objects.create(
            scientificNameWithoutAuthor='Speciesus unobserved',
            commonNames=['Unobserved Species'],
            type=Species.PLANT_TYPE,
        )
        Observation.objects.create(user=self.user, species=self.species1, image='test.jpg', datetime='2023-01-01T00:00:00Z')
        Observation.objects.create(user=self.user, species=self.species2, image='test2.jpg', datetime='2023-01-01T00:00:00Z')

    @patch('observation.management.commands.generate_content.generate_image')
    @patch('observation.management.commands.generate_content.gemini_generate_text_func')
    @patch('university.models.MultipleChoiceQuestion.objects.create')
    @patch('generation.question_generation.generate_questions')
    @patch('generation.description_generation.generate_descriptions')
    @patch('generation.illustration_generation.generate_illustration', wraps=original_generate_illustration)
    @patch('generation.illustration_generation.generate_illustration_transparent', wraps=original_generate_illustration_transparent)
    def test_generate_all_content_no_options(self,
                                             mock_service_gen_ill_transparent,
                                             mock_service_gen_illustration,
                                             mock_service_gen_descriptions,
                                             mock_service_gen_questions,
                                             mock_mcq_create,
                                             mock_command_generate_text,
                                             mock_command_generate_image
                                             ):
        mock_command_generate_image.return_value = self.valid_png_bytes
        mock_service_gen_descriptions.return_value = (["description text"], "raw")
        mock_service_gen_questions.return_value = ([{'question': 'Q1?', 'choices': ['A', 'B'], 'correct_choice': 0}], "raw")

        out = StringIO()
        call_command('generate_content', stdout=out)

        mock_service_gen_illustration.assert_called_once_with(mock_command_generate_image, self.species1)
        mock_service_gen_ill_transparent.assert_has_calls(
            [call(remove_background_by_pixel, self.species1), call(remove_background_by_pixel, self.species2)], any_order=True)
        self.assertEqual(mock_service_gen_ill_transparent.call_count, 2)
        mock_service_gen_descriptions.assert_called_once_with(mock_command_generate_text, self.species1)
        mock_service_gen_questions.assert_any_call(mock_command_generate_text, self.species1)
        mock_service_gen_questions.assert_any_call(mock_command_generate_text, self.species2)
        self.assertEqual(mock_service_gen_questions.call_count, 2)

        self.species1.refresh_from_db()
        self.assertTrue(self.species1.illustration.name)
        self.assertTrue(self.species1.illustration_transparent.name)
        self.assertEqual(self.species1.descriptions, ["description text"])

        self.species2.refresh_from_db()
        self.assertTrue(self.species2.illustration_transparent.name)
        
        self.assertEqual(mock_mcq_create.call_count, 2)