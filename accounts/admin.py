from django.contrib import admin
from .models import StaffProfile


@admin.register(StaffProfile)
class StaffProfileAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'job_title',
        'phone',
        'created_at'
    )

    search_fields = (
        'user__username',
        'user__email',
        'job_title'
    )