
from datetime import date
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from django.db.models.deletion import ProtectedError
from inquiries.forms import InquiryForm, QuotationForm

from .models import Customer, Inquiry, Quotation
from services.models import Service


class QuotePageDisplayTests(TestCase):

    def test_request_quote_page_renders_the_styled_form(self):
        response = self.client.get(reverse("request_quote"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'class="quote-form"')
        self.assertContains(response, 'name="full_name"')
        self.assertContains(response, "Submit Quote Request")


class ContactPageDisplayTests(TestCase):

    def test_contact_page_renders_the_styled_form(self):
        response = self.client.get(reverse("contact"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'class="contact-form"')
        self.assertContains(response, "Send Message")
        self.assertContains(response, "raheemraji360@gmail.com")


class CustomerModelTests(TestCase):

    def setUp(self):
        self.customer = Customer.objects.create(
            full_name="John Doe",
            email="john@example.com",
            phone="+2348012345678",
            company_name="Doe Enterprises"
        )

    def test_customer_creation(self):
        self.assertEqual(Customer.objects.count(), 1)

    def test_customer_string_representation(self):
        self.assertEqual(str(self.customer), "John Doe")

    def test_customer_ordering(self):
        Customer.objects.create(
            full_name="Abraham Smith",
            email="abraham@example.com",
            phone="+2348098765432"
        )

        customers = list(Customer.objects.all())

        self.assertEqual(customers[0].full_name, "Abraham Smith")
        self.assertEqual(customers[1].full_name, "John Doe")


class InquiryModelTests(TestCase):

    def setUp(self):
        self.customer = Customer.objects.create(
            full_name="Jane Doe",
            email="jane@example.com",
            phone="+2348012345678"
        )

        self.service = Service.objects.create(
            name="Aluminium Windows",
            slug="aluminium-windows",
            description="Aluminium window fabrication."
        )

        self.inquiry = Inquiry.objects.create(
            customer=self.customer,
            service=self.service,
            message="I need aluminium windows for my home."
        )

    def test_inquiry_creation(self):
        self.assertEqual(Inquiry.objects.count(), 1)

    def test_default_inquiry_type(self):
        self.assertEqual(self.inquiry.inquiry_type, "general")

    def test_default_inquiry_status(self):
        self.assertEqual(self.inquiry.status, "new")

    def test_inquiry_string_representation(self):
        self.assertEqual(str(self.inquiry), "Inquiry from Jane Doe")

    def test_inquiry_customer_relationship(self):
        self.assertEqual(
            self.customer.inquiries.first(),
            self.inquiry
        )

    def test_inquiry_service_relationship(self):
        self.assertEqual(self.inquiry.service, self.service)
        self.assertIn(self.inquiry, self.service.inquiries.all())

    def test_inquiry_can_exist_without_service(self):
        inquiry = Inquiry.objects.create(
            customer=self.customer,
            message="I have a general question."
        )

        self.assertIsNone(inquiry.service)

    def test_inquiry_ordering(self):
        older_inquiry = self.inquiry

        newer_inquiry = Inquiry.objects.create(
            customer=self.customer,
            message="I need a quotation.",
            inquiry_type="quote"
        )

        inquiries = list(Inquiry.objects.all())

        self.assertEqual(inquiries[0], newer_inquiry)
        self.assertEqual(inquiries[1], older_inquiry)


class QuotationModelTests(TestCase):

    def setUp(self):
        self.customer = Customer.objects.create(
            full_name="Michael Smith",
            email="michael@example.com",
            phone="+2348012345678"
        )

        self.inquiry = Inquiry.objects.create(
            customer=self.customer,
            message="I need a quotation for glass partitions."
        )

        self.quotation = Quotation.objects.create(
            inquiry=self.inquiry,
            amount=Decimal("250000.00"),
            valid_until=date(2026, 12, 31),
            notes="Quotation for office glass partitions."
        )

    def test_quotation_creation(self):
        self.assertEqual(Quotation.objects.count(), 1)

    def test_quotation_amount(self):
        self.assertEqual(
            self.quotation.amount,
            Decimal("250000.00")
        )

    def test_default_quotation_status(self):
        self.assertEqual(self.quotation.status, "draft")

    def test_quotation_string_representation(self):
        self.assertEqual(
            str(self.quotation),
            f"Quotation #{self.quotation.id}"
        )

    def test_quotation_inquiry_relationship(self):
        self.assertIn(
            self.quotation,
            self.inquiry.quotations.all()
        )

    def test_quotation_validity_date(self):
        self.assertEqual(
            self.quotation.valid_until,
            date(2026, 12, 31)
        )

    def test_quotation_can_have_empty_notes(self):
        quotation = Quotation.objects.create(
            inquiry=self.inquiry,
            amount=Decimal("150000.00")
        )

        self.assertEqual(quotation.notes, "")

    def test_quotation_protects_inquiry_from_deletion(self):
        with self.assertRaises(ProtectedError):
            self.inquiry.delete()


class InquiryFormTests(TestCase):

    
    def test_message_exceeding_maximum_length_is_invalid(self):
        data = self.valid_data.copy()
        data["message"] = "A" * 5001

        form = InquiryForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn("message", form.errors)

    def test_full_name_exceeding_maximum_length_is_invalid(self):
        data = self.valid_data.copy()
        data["full_name"] = "A" * 151

        form = InquiryForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn("full_name", form.errors)


    def setUp(self):
        self.service = Service.objects.create(
            name="Aluminium Windows",
            slug="aluminium-windows",
            description="Aluminium window fabrication."
        )

        self.inactive_service = Service.objects.create(
            name="Old Window Service",
            slug="old-window-service",
            description="Inactive service.",
            is_active=False
        )

        self.valid_data = {
            "full_name": "John Doe",
            "email": "john@example.com",
            "phone": "+2348012345678",
            "company_name": "Doe Enterprises",
            "service": str(self.service.pk),
            "message": "I need aluminium windows for my house."
        }

    def test_valid_inquiry_form(self):
        form = InquiryForm(data=self.valid_data)
        self.assertTrue(form.is_valid(), form.errors)

    def test_missing_required_fields(self):
        form = InquiryForm(data={})
        self.assertFalse(form.is_valid())

        self.assertIn("full_name", form.errors)
        self.assertIn("email", form.errors)
        self.assertIn("phone", form.errors)
        self.assertIn("message", form.errors)

    def test_invalid_email(self):
        data = self.valid_data.copy()
        data["email"] = "invalid-email"

        form = InquiryForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)

    def test_invalid_phone(self):
        data = self.valid_data.copy()
        data["phone"] = "abcdefgh"

        form = InquiryForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn("phone", form.errors)

    def test_phone_with_too_few_digits(self):
        data = self.valid_data.copy()
        data["phone"] = "12345"

        form = InquiryForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn("phone", form.errors)

    def test_optional_company_name(self):
        data = self.valid_data.copy()
        data["company_name"] = ""

        form = InquiryForm(data=data)
        self.assertTrue(form.is_valid(), form.errors)

    def test_name_and_message_are_trimmed(self):
        data = self.valid_data.copy()
        data["full_name"] = "  John Doe  "
        data["message"] = "  I need aluminium windows.  "

        form = InquiryForm(data=data)

        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["full_name"], "John Doe")
        self.assertEqual(
            form.cleaned_data["message"],
            "I need aluminium windows."
        )

    def test_short_message_is_invalid(self):
        data = self.valid_data.copy()
        data["message"] = "Too short"

        form = InquiryForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn("message", form.errors)

    def test_inactive_service_is_not_available(self):
        data = self.valid_data.copy()
        data["service"] = str(self.inactive_service.pk)

        form = InquiryForm(data=data)
        self.assertFalse(form.is_valid())
        self.assertIn("service", form.errors)

    def test_service_is_required_when_requested(self):
        data = self.valid_data.copy()
        data["service"] = ""

        form = InquiryForm(
            data=data,
            require_service=True
        )

        self.assertFalse(form.is_valid())
        self.assertIn("service", form.errors)

    def test_service_is_optional_by_default(self):
        data = self.valid_data.copy()
        data["service"] = ""

        form = InquiryForm(data=data)

        self.assertTrue(form.is_valid(), form.errors)


class QuotationFormTests(TestCase):

    def setUp(self):
        self.customer = Customer.objects.create(
            full_name="Jane Doe",
            email="jane@example.com",
            phone="+2348012345678"
        )

        self.inquiry = Inquiry.objects.create(
            customer=self.customer,
            message="I need a quotation for aluminium windows."
        )

        self.valid_data = {
            "amount": "250000.00",
            "status": "draft",
            "valid_until": "2026-12-31",
            "notes": "Quotation for aluminium windows."
        }

    def test_valid_quotation_form(self):
        form = QuotationForm(data=self.valid_data)

        self.assertTrue(form.is_valid(), form.errors)

    def test_zero_amount_is_invalid(self):
        data = self.valid_data.copy()
        data["amount"] = "0"

        form = QuotationForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn("amount", form.errors)

    def test_negative_amount_is_invalid(self):
        data = self.valid_data.copy()
        data["amount"] = "-100"

        form = QuotationForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn("amount", form.errors)

    def test_invalid_amount_is_rejected(self):
        data = self.valid_data.copy()
        data["amount"] = "not-a-number"

        form = QuotationForm(data=data)

        self.assertFalse(form.is_valid())
        self.assertIn("amount", form.errors)

    def test_empty_notes_are_allowed(self):
        data = self.valid_data.copy()
        data["notes"] = ""

        form = QuotationForm(data=data)

        self.assertTrue(form.is_valid(), form.errors)