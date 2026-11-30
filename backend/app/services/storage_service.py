from io import BytesIO
from uuid import uuid4

from fastapi import HTTPException, UploadFile
from PIL import Image, ImageOps

from app.core.database import get_database

BUCKET_NAME = "report-images"

MAX_FILE_SIZE = 5 * 1024 * 1024

MAX_PIXELS = 20_000_000

ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}


def validate_image(upload: UploadFile):

    raw = upload.file.read(MAX_FILE_SIZE + 1)

    if len(raw) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="Image must be smaller than 5 MB")

    if not raw:
        raise HTTPException(status_code=400, detail="Image is empty")

    try:
        with Image.open(BytesIO(raw)) as original:
            if original.format not in ALLOWED_FORMATS:
                raise ValueError("Unsupported image format")

            if original.width * original.height > MAX_PIXELS:
                raise ValueError("Image dimensions are too large")

            original.verify()

        with Image.open(BytesIO(raw)) as original:
            image = ImageOps.exif_transpose(original).convert("RGB")

            image.thumbnail((1600, 1600), Image.Resampling.LANCZOS)

            clean_image = Image.new("RGB", image.size)

            clean_image.paste(image)

    except Exception:
        raise HTTPException(status_code=400, detail="Invalid or unsupported image")

    buffer = BytesIO()

    clean_image.save(buffer, format="JPEG", quality=90, optimize=True)

    if buffer.tell() > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="Processed image is too large")

    return clean_image, buffer.getvalue()


def upload_report_image(user_id, report_id, image_bytes):

    database = get_database()

    filename = f"{uuid4()}.jpg"

    path = f"{user_id}/{report_id}/{filename}"

    database.storage.from_(BUCKET_NAME).upload(
        path=path,
        file=image_bytes,
        file_options={"content-type": "image/jpeg", "upsert": "false"},
    )

    return path


def get_signed_image_url(path, expires_in=300):

    database = get_database()

    response = database.storage.from_(BUCKET_NAME).create_signed_url(path, expires_in)

    return response.get("signedURL") or response.get("signedUrl")


def delete_report_image(path):

    database = get_database()

    database.storage.from_(BUCKET_NAME).remove([path])
