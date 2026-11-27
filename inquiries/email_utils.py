
import logging

from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string

logger = logging.getLogger(__name__)


def send_inquiry_notifications(inquiry):

    customer = inquiry.customer

    context = {
        'customer': customer,
        'inquiry': inquiry,
    }

    # Company notification
    try:
        company_message = render_to_string(
            'emails/company_notification.html',
            context
        )

        send_mail(
            subject=f'New Enquiry from {customer.full_name}',
            message=(
                f'New enquiry received from {customer.full_name}. '
                f'Customer email: {customer.email}'
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.COMPANY_EMAIL],
            html_message=company_message,
            fail_silently=False,
        )

    except Exception:
        logger.exception(
            "Failed to send company notification for inquiry %s",
            inquiry.id
        )

    # Customer confirmation
    try:
        customer_message = render_to_string(
            'emails/customer_confirmation.html',
            context
        )

        send_mail(
            subject='We have received your enquiry - Jams & Jams',
            message=(
                f'Dear {customer.full_name}, '
                'thank you for contacting Jams & Jams. '
                'We have received your submission.'
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[customer.email],
            html_message=customer_message,
            fail_silently=False,
        )

    except Exception:
        logger.exception(
            "Failed to send customer confirmation for inquiry %s",
            inquiry.id
        )
