
from django.test import TestCase
from django.urls import reverse

from services.models import Service
from projects.models import Project


class HomePageTests(TestCase):

    def setUp(self):
        # Create active services
        for number in range(7):
            Service.objects.create(
                name=f"Service {number}",
                slug=f"service-{number}",
                description=f"Description for service {number}."
            )

        # Create an inactive service
        Service.objects.create(
            name="Inactive Service",
            slug="inactive-service",
            description="This service should not appear.",
            is_active=False
        )

        # Create featured projects
        for number in range(4):
            Project.objects.create(
                title=f"Featured Project {number}",
                slug=f"featured-project-{number}",
                description="A featured project.",
                location="Lagos, Nigeria",
                is_featured=True
            )

        # Create a non-featured project
        Project.objects.create(
            title="Regular Project",
            slug="regular-project",
            description="A regular project.",
            location="Ikeja, Lagos",
            is_featured=False
        )

    def test_homepage_returns_200(self):
        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)

    def test_homepage_uses_correct_template(self):
        response = self.client.get(reverse('home'))

        self.assertTemplateUsed(response, 'core/home.html')

    def test_homepage_displays_only_six_services(self):
        response = self.client.get(reverse('home'))

        self.assertEqual(len(response.context['services']), 6)

    def test_homepage_excludes_inactive_services(self):
        response = self.client.get(reverse('home'))

        service_names = [
            service.name
            for service in response.context['services']
        ]

        self.assertNotIn('Inactive Service', service_names)

    def test_homepage_displays_only_three_featured_projects(self):
        response = self.client.get(reverse('home'))

        self.assertEqual(
            len(response.context['featured_projects']),
            3
        )

    def test_homepage_displays_only_featured_projects(self):
        response = self.client.get(reverse('home'))

        projects = response.context['featured_projects']

        for project in projects:
            self.assertTrue(project.is_featured)


class AboutPageTests(TestCase):

    def test_about_page_returns_200(self):
        response = self.client.get(reverse('about'))

        self.assertEqual(response.status_code, 200)

    def test_about_page_uses_correct_template(self):
        response = self.client.get(reverse('about'))

        self.assertTemplateUsed(response, 'core/about.html')


class ProcessPageTests(TestCase):

    def test_process_page_returns_200(self):
        response = self.client.get(reverse('process'))

        self.assertEqual(response.status_code, 200)

    def test_process_page_uses_correct_template(self):
        response = self.client.get(reverse('process'))

        self.assertTemplateUsed(response, 'core/process.html')
