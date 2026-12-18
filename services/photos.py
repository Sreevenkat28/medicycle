"""Photo checks for item listings.

Every upload is opened with Pillow (so only real images get through), shrunk to at most 1280 px and
re-saved as JPEG. Re-saving drops EXIF metadata such as GPS location."""
import io

from PIL import Image, ImageOps, UnidentifiedImageError

from services.common import ServiceError

MIN_PHOTOS = 1
MAX_PHOTOS = 3
MAX_BYTES = 6 * 1024 * 1024
MAX_SIDE = 1280
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}
Image.MAX_IMAGE_PIXELS = 40_000_000  # refuse decompression bombs


def process(raw_images):
    """raw_images: list of bytes. Returns cleaned JPEG bytes, or raises ServiceError."""
    raw_images = [r for r in (raw_images or []) if r]
    if len(raw_images) < MIN_PHOTOS:
        raise ServiceError("Add at least one photo that shows the packaging and the expiry date.")
    if len(raw_images) > MAX_PHOTOS:
        raise ServiceError(f"Add at most {MAX_PHOTOS} photos.")
    cleaned = []
    for i, raw in enumerate(raw_images, 1):
        if len(raw) > MAX_BYTES:
            raise ServiceError(f"Photo {i} is larger than 6 MB. Use a smaller photo.")
        try:
            with Image.open(io.BytesIO(raw)) as probe:
                if probe.format not in ALLOWED_FORMATS:
                    raise ServiceError(f"Photo {i} must be a JPG, PNG or WEBP image.")
                probe.verify()
            with Image.open(io.BytesIO(raw)) as img:
                img = ImageOps.exif_transpose(img).convert("RGB")
                img.thumbnail((MAX_SIDE, MAX_SIDE))
                out = io.BytesIO()
                img.save(out, "JPEG", quality=82, optimize=True)
                cleaned.append(out.getvalue())
        except ServiceError:
            raise
        except (UnidentifiedImageError, Image.DecompressionBombError, OSError, SyntaxError, ValueError):
            raise ServiceError(f"Photo {i} couldn't be read as an image.")
    return cleaned
