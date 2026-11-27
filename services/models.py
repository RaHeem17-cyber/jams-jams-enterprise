from django.db import models
from django.core.validators import FileExtensionValidator
from core.validators import validate_uploaded_image

class Service(models.Model):

    name = models.CharField(max_length=150)

    slug = models.SlugField(unique=True)

    description = models.TextField()

    image = models.ImageField(
    upload_to='services/',
    blank=True,
    null=True,
    validators=[
        FileExtensionValidator(
            allowed_extensions=['jpg', 'jpeg', 'png', 'webp']
        ),
        validate_uploaded_image,
    ]
)
    
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']
        verbose_name = 'Service'
        verbose_name_plural = 'Services'