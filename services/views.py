
from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from .models import Service


def service_list(request):
    search_query = request.GET.get('q', '')

    services = Service.objects.filter(is_active=True)

    if search_query:
        services = services.filter(
            name__icontains=search_query
        ) | services.filter(
            description__icontains=search_query
        )

    paginator = Paginator(services.distinct(), 6)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    context = {
        'services': page_obj,
        'page_obj': page_obj,
        'search_query': search_query,
    }

    return render(request, 'services/service_list.html', context)


def service_detail(request, slug):
    service = get_object_or_404(
        Service,
        slug=slug,
        is_active=True
    )

    related_services = Service.objects.filter(
        is_active=True
    ).exclude(
        id=service.id
    )[:3]

    context = {
        'service': service,
        'related_services': related_services,
    }

    return render(
        request,
        'services/service_detail.html',
        context
    )
