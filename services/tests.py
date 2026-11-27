
from django.test import TestCase
from django.core.exceptions import ValidationError
from django.urls import reverse

from .models import Service


class ServiceModelTests(TestCase):

    def setUp(self):
        self.service = Service.objects.create(
            name="Aluminium Windows",
            slug="aluminium-windows",
            description="High-quality aluminium window fabrication."
        )

    def test_service_creation(self):
        """A service should be saved successfully."""
        self.assertEqual(Service.objects.count(), 1)

    def test_service_name(self):
        """The service should store its correct name."""
        self.assertEqual(self.service.name, "Aluminium Windows")

    def test_service_slug(self):
        """The service should store its correct slug."""
        self.assertEqual(self.service.slug, "aluminium-windows")

    def test_service_string_representation(self):
        """The string representation should return the service name."""
        self.assertEqual(str(self.service), "Aluminium Windows")

    def test_service_is_active_by_default(self):
        """New services should be active by default."""
        self.assertTrue(self.service.is_active)

    def test_service_timestamps(self):
        """Creation and update timestamps should be populated."""
        self.assertIsNotNone(self.service.created_at)
        self.assertIsNotNone(self.service.updated_at)

    def test_duplicate_slug_is_invalid(self):
        """Two services should not share the same slug."""
        duplicate_service = Service(
            name="Sliding Doors",
            slug="aluminium-windows",
            description="Sliding door fabrication."
        )

        with self.assertRaises(ValidationError):
            duplicate_service.full_clean()

    def test_service_ordering(self):
        """Services should be ordered alphabetically by name."""
        Service.objects.create(
            name="Glass Partitions",
            slug="glass-partitions",
            description="Office glass partitions."
        )

        Service.objects.create(
            name="Awning Windows",
            slug="awning-windows",
            description="Awning window fabrication."
        )

        services = list(Service.objects.values_list("name", flat=True))

        self.assertEqual(
            services,
            ["Aluminium Windows", "Awning Windows", "Glass Partitions"]
        )


class ServiceDescriptionDisplayTests(TestCase):

    def setUp(self):
        self.description = (
            "One two three four five six seven eight nine ten "
            "eleven twelve thirteen fourteen fifteen sixteen seventeen "
            "eighteen nineteen twenty twenty-one twenty-two."
        )
        self.service = Service.objects.create(
            name="Aluminium Windows",
            slug="aluminium-windows",
            description=self.description
        )

    def test_service_list_shows_a_short_description(self):
        response = self.client.get(reverse("service_list"))

        self.assertContains(response, "One two three four five six")
        self.assertNotContains(response, "nineteen twenty twenty-one")

    def test_service_detail_shows_the_full_description(self):
        response = self.client.get(
            reverse("service_detail", args=(self.service.slug,))
        )

        self.assertContains(response, self.description)
