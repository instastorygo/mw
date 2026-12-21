import secrets
from pathlib import Path

import boto3
from fastapi import UploadFile

from app.core.config import settings
from app.core.errors import NotFound, ValidationError

MAX_BYTES = settings.creator_media_max_bytes


def _client():
    return boto3.client("s3", region_name=settings.s3_region)


def read_upload(upload: UploadFile) -> tuple[bytes, str, str]:
    data = upload.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValidationError(f"Media must be smaller than {MAX_BYTES // (1024 * 1024)} MB")
    if not data:
        raise ValidationError("Empty media file")

    if data.startswith(b"\xff\xd8\xff"):
        return data, "image/jpeg", "jpg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return data, "image/png", "png"
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return data, "image/webp", "webp"
    if len(data) >= 12 and data[4:8] == b"ftyp":
        return data, "video/mp4", "mp4"
    if data.startswith(b"\x1a\x45\xdf\xa3"):
        return data, "video/webm", "webm"
    raise ValidationError("Upload a valid JPEG, PNG, WebP, MP4 or WebM file")


def save_media(creator_id: str, data: bytes, content_type: str, extension: str) -> str:
    key = f"creators/{creator_id}/{secrets.token_hex(20)}.{extension}"
    if settings.creator_media_bucket:
        _client().put_object(
            Bucket=settings.creator_media_bucket,
            Key=key,
            Body=data,
            ContentType=content_type,
            ServerSideEncryption="AES256",
            CacheControl="private, no-store",
        )
        return key

    root = Path(settings.creator_media_dir).resolve()
    target = (root / key).resolve()
    if root not in target.parents:
        raise ValidationError("Invalid media storage path")
    target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    target.write_bytes(data)
    target.chmod(0o600)
    return key


def read_media(storage_key: str, start: int, length: int) -> bytes:
    if not storage_key.startswith("creators/") or ".." in Path(storage_key).parts:
        raise NotFound("Media not found")
    if settings.creator_media_bucket:
        result = _client().get_object(
            Bucket=settings.creator_media_bucket,
            Key=storage_key,
            Range=f"bytes={start}-{start + length - 1}",
        )
        return result["Body"].read()

    root = Path(settings.creator_media_dir).resolve()
    target = (root / storage_key).resolve()
    if root not in target.parents or not target.is_file():
        raise NotFound("Media not found")
    with target.open("rb") as media:
        media.seek(start)
        return media.read(length)


def media_size(storage_key: str) -> int:
    if settings.creator_media_bucket:
        result = _client().head_object(Bucket=settings.creator_media_bucket, Key=storage_key)
        return int(result["ContentLength"])
    root = Path(settings.creator_media_dir).resolve()
    target = (root / storage_key).resolve()
    if root not in target.parents or not target.is_file():
        raise NotFound("Media not found")
    return target.stat().st_size


def remove_media(storage_key: str) -> None:
    if not storage_key.startswith("creators/") or ".." in Path(storage_key).parts:
        raise NotFound("Media not found")
    if settings.creator_media_bucket:
        _client().delete_object(Bucket=settings.creator_media_bucket, Key=storage_key)
        return
    root = Path(settings.creator_media_dir).resolve()
    target = (root / storage_key).resolve()
    if root not in target.parents:
        raise NotFound("Media not found")
    if target.exists():
        target.unlink()
