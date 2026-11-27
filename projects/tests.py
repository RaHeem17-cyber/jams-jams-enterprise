
from datetime import date

from django.test import TestCase
from django.core.exceptions import ValidationError
from django.urls import reverse

from .models import Project
from services.models import Service


class ProjectListDisplayTests(TestCase):

    def test_project_list_renders_styled_cards_and_search(self):
        Project.objects.create(
            title="Glass Office",
            slug="glass-office",
            description="A modern office glass installation.",
            location="Lagos, Nigeria",
            is_featured=True
        )

        response = self.client.get(reverse("project_list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'class="project-search-form"')
        self.assertContains(response, "featured-project-card")
        self.assertContains(response, "Glass Office")
        self.assertContains(response, "View project")


class ProjectDetailDisplayTests(TestCase):

    def test_project_detail_renders_project_information(self):
        service = Service.objects.create(
            name="Glass Doors",
            slug="glass-doors",
            description="Glass door fabrication."
        )
        project = Project.objects.create(
            title="Residential Windows",
            slug="residential-windows",
            description="A residential window installation.",
            location="Lagos, Nigeria",
            completion_date=date(2026, 5, 20),
            is_featured=True
        )
        project.services.add(service)

        response = self.client.get(
            reverse("project_detail", args=(project.slug,))
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'class="project-detail-media"')
        self.assertContains(response, "A residential window installation.")
        self.assertContains(response, "Lagos, Nigeria")
        self.assertContains(response, "May 2026")
        self.assertContains(response, "Glass Doors")
        self.assertContains(response, "Discuss a Similar Project")


class ProjectModelTests(TestCase):

    def setUp(self):
        self.service = Service.objects.create(
            name="Aluminium Windows",
            slug="aluminium-windows",
            description="Aluminium window fabrication."
        )

        self.project = Project.objects.create(
            title="Luxury Residential Windows",
            slug="luxury-residential-windows",
            description="A residential aluminium window project.",
            location="Lagos, Nigeria",
            completion_date=date(2026, 5, 20),
            is_featured=True
        )

        self.project.services.add(self.service)

    def test_project_creation(self):
        self.assertEqual(Project.objects.count(), 1)

    def test_project_title(self):
        self.assertEqual(
            self.project.title,
            "Luxury Residential Windows"
        )

    def test_project_slug(self):
        self.assertEqual(
            self.project.slug,
            "luxury-residential-windows"
        )

    def test_project_string_representation(self):
        self.assertEqual(
            str(self.project),
            "Luxury Residential Windows"
        )

    def test_project_service_relationship(self):
        self.assertIn(
            self.service,
            self.project.services.all()
        )

        self.assertIn(
            self.project,
            self.service.projects.all()
        )

    def test_project_featured_status(self):
        self.assertTrue(self.project.is_featured)

    def test_project_completion_date(self):
        self.assertEqual(
            self.project.completion_date,
            date(2026, 5, 20)
        )

    def test_project_ordering(self):
        older_project = Project.objects.create(
            title="Office Glass Partitions",
            slug="office-glass-partitions",
            description="Office glass partition installation.",
            location="Ikeja, Lagos"
        )

        projects = list(Project.objects.all())

        self.assertEqual(projects[0], older_project)
        self.assertEqual(projects[1], self.project)
