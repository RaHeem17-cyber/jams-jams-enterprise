
import re

from django import forms
from services.models import Service
from .models import Quotation


class InquiryForm(forms.Form):

    full_name = forms.CharField(
        max_length=150,
        min_length=2,
        label="Full Name",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your full name'
        })
    )

    email = forms.EmailField(
        max_length=254,
        label="Email Address",
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email address'
        })
    )

    phone = forms.CharField(
        max_length=20,
        label="Phone Number",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your phone number'
        })
    )

    company_name = forms.CharField(
        max_length=150,
        required=False,
        label="Company Name (Optional)",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your company name'
        })
    )

    service = forms.ModelChoiceField(
        queryset=Service.objects.none(),
        required=False,
        empty_label="Select a service",
        label="Service",
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )

    message = forms.CharField(
        min_length=10,
        max_length=5000,
        label="How can we help?",
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 5,
            'placeholder': 'Tell us about your project or enquiry...'
        })
    )

    def __init__(self, *args, require_service=False, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['service'].queryset = Service.objects.filter(
            is_active=True
        )

        self.fields['service'].required = require_service

    def clean_full_name(self):
        full_name = self.cleaned_data['full_name'].strip()

        if not full_name:
            raise forms.ValidationError(
                "Please enter your full name."
            )

        return full_name

    def clean_phone(self):
        phone = self.cleaned_data['phone'].strip()

        if not re.fullmatch(r'\+?[\d\s().-]+', phone):
            raise forms.ValidationError(
                "Enter a valid phone number."
            )

        digit_count = len(re.sub(r'\D', '', phone))

        if not 7 <= digit_count <= 15:
            raise forms.ValidationError(
                "Phone number must contain between 7 and 15 digits."
            )

        return phone

    def clean_company_name(self):
        return self.cleaned_data['company_name'].strip()

    def clean_message(self):
        message = self.cleaned_data['message'].strip()

        if len(message) < 10:
            raise forms.ValidationError(
                "Please provide more details (at least 10 characters)."
            )

        return message


class QuotationForm(forms.ModelForm):

    class Meta:
        model = Quotation
        fields = ['amount', 'status', 'valid_until', 'notes']

        widgets = {
            'amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter quotation amount',
                'step': '0.01',
                'min': '0.01',
            }),
            'status': forms.Select(attrs={
                'class': 'form-select',
            }),
            'valid_until': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Add quotation details or notes...',
            }),
        }

    def clean_amount(self):
        amount = self.cleaned_data['amount']

        if amount <= 0:
            raise forms.ValidationError(
                'The quotation amount must be greater than zero.'
            )

        return amount
