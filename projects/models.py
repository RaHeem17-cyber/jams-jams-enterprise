from django.db import models
from django.core.validators import FileExtensionValidator
from .validators import validate_project_image

class Project(models.Model):

    title = models.CharField(max_length=200)

    slug = models.SlugField(unique=True)

    description = models.TextField()

    services = models.ManyToManyField(
        'services.Service',
        related_name='projects'
    )

    image = models.ImageField(
    upload_to='projects/',
    blank=True,
    null=True,
    validators=[
        FileExtensionValidator(
            allowed_extensions=['jpg', 'jpeg', 'png', 'webp']
        ),
        validate_project_image,
    ]
)

    location = models.CharField(max_length=150)

    completion_date = models.DateField(
        blank=True,
        null=True
    )

    is_featured = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-created_at']