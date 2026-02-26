from django.test import TestCase
from .models import ExampleModel
from .serilizers import ExampleModelSerializer

# Create your tests here.
class ExampleModelTestCase(TestCase):
    def setUp(self):
        self.example = ExampleModel.objects.create(name="Test Example")

    def test_example_model_creation(self):
        self.assertEqual(self.example.name, "Test Example")
        self.assertEqual(str(self.example), "Test Example")

    def test_example_model_serializer(self):
        serializer = ExampleModelSerializer(instance=self.example)
        expected_data = {"id": self.example.id, "name": "Test Example"}
        self.assertEqual(serializer.data, expected_data)
