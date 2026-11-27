from django.shortcuts import render, get_object_or_404
from .models import Project

from django.core.paginator import Paginator
from django.db.models import Q


def project_list(request):

    search_query = request.GET.get('q', '')

    projects = Project.objects.all()

    if search_query:
        projects = projects.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(location__icontains=search_query)
        )

    paginator = Paginator(projects, 6)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    featured_projects = Project.objects.filter(
        is_featured=True
    )[:3]

    context = {
        'projects': page_obj,
        'page_obj': page_obj,
        'featured_projects': featured_projects,
        'search_query': search_query,
    }

    return render(request, 'projects/project_list.html', context)


def project_detail(request, slug):

    project = get_object_or_404(
        Project,
        slug=slug
    )

    context = {
        'project': project
    }

    return render(
        request,
        'projects/project_detail.html',
        context
    )