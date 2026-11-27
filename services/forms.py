
from django import forms
from .models import Service


class ServiceForm(forms.ModelForm):

    class Meta:
        model = Service

        fields = [
            'name',
            'slug',
            'description',
            'image',
            'is_active',
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter service name'
            }),

            'slug': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'service-name'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5
            }),

            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control'
            }),

            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }
