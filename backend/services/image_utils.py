import base64
from PIL import Image
import io
from typing import Tuple


def resize_image(
    image_bytes: bytes,
    max_size: Tuple[int, int] = (1024, 1024)
) -> bytes:
    img = Image.open(io.BytesIO(image_bytes))
    img.thumbnail(max_size, Image.Resampling.LANCZOS)
    buffer = io.BytesIO()
    img.save(buffer, format="PNG", optimize=True)
    return buffer.getvalue()


def image_to_base64(image_bytes: bytes) -> str:
    return base64.b64encode(image_bytes).decode("utf-8")


def base64_to_image(base64_string: str) -> bytes:
    return base64.b64decode(base64_string)


def get_image_format(image_bytes: bytes) -> str:
    img = Image.open(io.BytesIO(image_bytes))
    return img.format.lower()


def validate_image(image_bytes: bytes, max_size_mb: int = 10) -> bool:
    if len(image_bytes) > max_size_mb * 1024 * 1024:
        return False

    try:
        img = Image.open(io.BytesIO(image_bytes))
        img.verify()
        return True
    except Exception:
        return False


def create_mask_from_prompt(
    image_bytes: bytes,
    region: str = "center"
) -> bytes:
    img = Image.open(io.BytesIO(image_bytes))
    width, height = img.size
    mask = Image.new("L", (width, height), 0)

    if region == "center":
        left = width // 4
        top = height // 4
        right = 3 * width // 4
        bottom = 3 * height // 4
    elif region == "top":
        left, top, right, bottom = 0, 0, width, height // 2
    elif region == "bottom":
        left, top, right, bottom = 0, height // 2, width, height
    else:
        left, top, right, bottom = 0, 0, width, height

    from PIL import ImageDraw
    draw = ImageDraw.Draw(mask)
    draw.rectangle([left, top, right, bottom], fill=255)

    buffer = io.BytesIO()
    mask.save(buffer, format="PNG")
    return buffer.getvalue()
