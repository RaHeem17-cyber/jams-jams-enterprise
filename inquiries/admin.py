
from django.contrib import admin
from .models import Customer, Inquiry, Quotation


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'phone', 'company_name', 'created_at')
    search_fields = ('full_name', 'email', 'phone')


@admin.register(Inquiry)
class InquiryAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'customer',
        'inquiry_type',
        'service',
        'status',
        'created_at'
    )

    list_filter = ('inquiry_type', 'status', 'created_at')
    search_fields = (
        'customer__full_name',
        'customer__email',
        'message'
    )


@admin.register(Quotation)
class QuotationAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'inquiry',
        'amount',
        'status',
        'valid_until',
        'created_at'
    )

    list_filter = ('status', 'created_at')
    search_fields = ('inquiry__customer__full_name',)
