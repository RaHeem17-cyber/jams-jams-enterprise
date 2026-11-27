from django.shortcuts import render, redirect
from django.contrib import messages
from django.db import transaction
from .email_utils import send_inquiry_notifications
from .forms import InquiryForm
from .models import Customer, Inquiry


def handle_inquiry(request, inquiry_type, template_name):

    require_service = inquiry_type == 'quote'

    form = InquiryForm(
        request.POST or None,
        require_service=require_service
    )

    if request.method == 'POST':

        if form.is_valid():

            with transaction.atomic():

                customer, created = Customer.objects.get_or_create(
                    email=form.cleaned_data['email'],
                    phone=form.cleaned_data['phone'],
                    defaults={
                        'full_name': form.cleaned_data['full_name'],
                        'company_name': form.cleaned_data['company_name'],
                    }
                )

                inquiry = Inquiry.objects.create(
                    customer=customer,
                    service=form.cleaned_data['service'],
                    inquiry_type=inquiry_type,
                    message=form.cleaned_data['message']
                )

                # Safely send email after the database transaction commits
                transaction.on_commit(
                    lambda: send_inquiry_notifications(inquiry)
                )

            messages.success(
                request,
                "Thank you! Your submission has been received."
            )

            if inquiry_type == 'quote':
                return redirect('request_quote')

            return redirect('contact')

    return render(request, template_name, {'form': form})


def contact(request):
    return handle_inquiry(
        request,
        'general',
        'inquiries/contact.html'
    )


def request_quote(request):
    return handle_inquiry(
        request,
        'quote',
        'inquiries/request_quote.html'
    )