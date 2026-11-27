
from django import forms
from .models import Project
from .validators import validate_project_image


class ProjectForm(forms.ModelForm):

    class Meta:
        model = Project

        fields = [
            'title',
            'slug',
            'description',
            'services',
            'image',
            'location',
            'completion_date',
            'is_featured',
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter project title'
            }),

            'slug': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'project-name'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Describe the project'
            }),

            'services': forms.SelectMultiple(attrs={
                'class': 'form-select'
            }),

            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': '.jpg,.jpeg,.png,.webp'
            }),

            'location': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter project location'
            }),

            'completion_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),

            'is_featured': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }

    def clean_image(self):
        image = self.cleaned_data.get('image')

        if image:
            validate_project_image(image)

        return image
