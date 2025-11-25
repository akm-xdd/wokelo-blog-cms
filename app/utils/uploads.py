from typing import Tuple
from io import BytesIO
from PIL import Image


class FileValidationError(Exception):
    """Custom exception for file validation errors"""
    pass


def validate_file_size(file_content: bytes, max_size_mb: float = 5) -> None:
    """
    Validate file size against maximum allowed size.

    Args:
        file_content: File content in bytes
        max_size_mb: Maximum allowed size in MB

    Raises:
        FileValidationError: If file exceeds size limit
    """
    file_size_mb = len(file_content) / (1024 * 1024)
    if file_size_mb > max_size_mb:
        raise FileValidationError(
            f"File size ({file_size_mb:.2f}MB) exceeds {max_size_mb}MB limit"
        )


def is_animated_gif(file_content: bytes) -> bool:
    """Check if image is an animated GIF"""
    try:
        image = Image.open(BytesIO(file_content))
        return getattr(image, "is_animated", False)
    except:
        return False


def convert_to_webp(
        file_content: bytes,
        filename: str,
        quality: int = 85
) -> Tuple[bytes, str]:
    """
    Convert image to WebP format. Skips animated GIFs.

    Args:
        file_content: Original image content in bytes
        filename: Original filename
        quality: WebP quality (1-100)

    Returns:
        Tuple of (converted_content, new_filename)
    """
    # Skip animated GIFs
    if is_animated_gif(file_content):
        return file_content, filename

    image = Image.open(BytesIO(file_content))

    # Convert to RGB if necessary (for transparency handling)
    if image.mode in ('RGBA', 'LA', 'P'):
        background = Image.new('RGB', image.size, (255, 255, 255))
        if image.mode == 'P':
            image = image.convert('RGBA')
        background.paste(image, mask=image.split()[-1] if image.mode in ('RGBA', 'LA') else None)
        image = background

    webp_buffer = BytesIO()
    image.save(webp_buffer, format='WEBP', quality=quality, optimize=True)

    # Update filename extension
    new_filename = f"{filename.rsplit('.', 1)[0]}.webp"

    return webp_buffer.getvalue(), new_filename