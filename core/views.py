from django.shortcuts import render

from services.models import Service
from projects.models import Project


def home(request):
    services = Service.objects.filter(
        is_active=True
    )[:6]

    featured_projects = Project.objects.filter(
        is_featured=True
    ).order_by('-created_at')[:3]

    context = {
        'services': services,
        'featured_projects': featured_projects,
    }

    return render(request, 'core/home.html', context)


def about(request):
    return render(request, 'core/about.html')


def process(request):
    return render(request, 'core/process.html')