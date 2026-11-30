import base64
from io import BytesIO
from pathlib import Path
from uuid import UUID, uuid4

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError
from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile
from PIL import Image
from pydantic import Field
from sqlalchemy.orm import Session

from app.access import database, identity
from app.ai.contracts import Contract
from app.ai.provider import GenerationError
from app.models import Upload, User
from app.pdf_extract import extract_isolated

router = APIRouter(prefix="/api/v1/uploads", tags=["Uploads"])
LIMIT = 5 * 1024 * 1024


class Extracted(Contract):
    text: str = Field(min_length=1, max_length=7500)


def store(settings):
    if not settings.s3_bucket:
        raise HTTPException(503, "File storage requires an S3-compatible bucket.")
    return boto3.client(
        "s3",
        endpoint_url=settings.s3_endpoint_url,
        region_name=settings.s3_region,
        config=Config(connect_timeout=4, read_timeout=10, retries={"max_attempts": 1}),
    )


def extract(data, filename, mime, provider):
    ext = Path(filename).suffix.lower()
    if ext == ".txt" and mime in ("text/plain", "application/octet-stream"):
        try:
            text = data.decode("utf-8-sig")
        except UnicodeError:
            raise HTTPException(422, "Text files must use UTF-8.") from None
        if "\x00" in text:
            raise HTTPException(422, "Invalid text file.")
    elif ext == ".pdf" and mime == "application/pdf" and data.startswith(b"%PDF-"):
        text = extract_isolated(data)
    elif ext in (".png", ".jpg", ".jpeg") and mime in ("image/png", "image/jpeg"):
        try:
            image = Image.open(BytesIO(data))
            if (
                (image.format, image.get_format_mimetype())
                != (("PNG", "image/png") if ext == ".png" else ("JPEG", "image/jpeg"))
                or image.get_format_mimetype() != mime
                or image.width * image.height > 8000000
            ):
                raise ValueError()
            image.load()
            image.thumbnail((1200, 1200))
            cleaned = BytesIO()
            image.convert("RGB").save(cleaned, format="JPEG", quality=82)
        except Exception:
            raise HTTPException(422, "Invalid or oversized image.") from None
        try:
            result = provider.describe_image(
                base64.b64encode(cleaned.getvalue()).decode(), Extracted
            )
        except GenerationError:
            raise HTTPException(
                503, "Image understanding is temporarily unavailable."
            ) from None
        text = result.text
    else:
        raise HTTPException(415, "Choose a UTF-8 text file, readable PDF, PNG or JPEG.")
    if not text.strip():
        raise HTTPException(
            422, "No readable text found. Scanned PDFs require a text layer."
        )
    if len(text.strip()) > 7500:
        raise HTTPException(422, "Use an excerpt of up to 7,500 characters.")
    return text.strip()


@router.post("", status_code=201)
def upload(
    file: UploadFile,
    request: Request,
    db: Session = Depends(database),
    user: User = Depends(identity),
):
    data = file.file.read(LIMIT + 1)
    if len(data) > LIMIT or not data:
        raise HTTPException(413, "Choose a nonempty file up to 5 MB.")
    config = request.app.state.settings
    client = store(config)
    text = extract(
        data, file.filename or "", file.content_type, request.app.state.provider
    )
    key = f"{user.id}/{uuid4().hex}"
    try:
        client.put_object(
            Bucket=config.s3_bucket, Key=key, Body=data, ContentType=file.content_type
        )
    except (BotoCoreError, ClientError):
        raise HTTPException(503, "File storage is temporarily unavailable.") from None
    row = Upload(
        user_id=user.id,
        file_key=key,
        file_type=file.content_type,
        file_size=len(data),
        extracted=text,
    )
    try:
        db.add(row)
        db.flush()
        result = {"id": row.id, "preview": text[:600], "type": row.file_type}
        db.commit()
    except Exception:
        db.rollback()
        client.delete_object(Bucket=config.s3_bucket, Key=key)
        raise
    return result
