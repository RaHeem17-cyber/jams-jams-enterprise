
from django.core.exceptions import ValidationError
from PIL import Image, UnidentifiedImageError


MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5 MB
MAX_IMAGE_PIXELS = 25_000_000

ALLOWED_IMAGE_FORMATS = ['JPEG', 'PNG', 'WEBP']


def validate_project_image(uploaded_file):

    # 1. Check file size
    if uploaded_file.size > MAX_IMAGE_SIZE:
        raise ValidationError(
            'Image size cannot exceed 5 MB.'
        )

    try:
        # 2. Open and inspect the actual image
        uploaded_file.seek(0)

        with Image.open(uploaded_file) as image:

            if image.format not in ALLOWED_IMAGE_FORMATS:
                raise ValidationError(
                    'Only JPEG, PNG and WebP images are allowed.'
                )

            width, height = image.size

            # 3. Check image dimensions
            if width * height > MAX_IMAGE_PIXELS:
                raise ValidationError(
                    'Image dimensions are too large.'
                )

            # 4. Verify that the image is not corrupted
            image.verify()

    except ValidationError:
        raise

    except (
        UnidentifiedImageError,
        OSError,
        ValueError,
        Image.DecompressionBombError
    ):
        raise ValidationError(
            'Upload a valid image file.'
        )

    finally:
        uploaded_file.seek(0)
