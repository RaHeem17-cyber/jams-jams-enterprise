from django.contrib import admin
from .models import Project


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'location',
        'is_featured',
        'completion_date',
        'created_at'
    )

    list_filter = (
        'is_featured',
        'completion_date',
        'created_at'
    )

    search_fields = (
        'title',
        'description',
        'location'
    )

    prepopulated_fields = {
        'slug': ('title',)
    }

    filter_horizontal = ('services',)