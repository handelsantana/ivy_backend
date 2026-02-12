from __future__ import annotations

import logging

import boto3
from botocore.config import Config

from app.core.config import settings

logger = logging.getLogger(__name__)

_s3_client = None


def _build_endpoint(endpoint: str) -> str:
    if endpoint.startswith("http://") or endpoint.startswith("https://"):
        return endpoint
    return f"https://{endpoint}"


def _s3_configured() -> bool:
    return all(
        [
            settings.S3_ENDPOINT,
            settings.S3_REGION,
            settings.S3_BUCKET,
            settings.S3_ACCESS_KEY_ID,
            settings.S3_SECRET_ACCESS_KEY,
        ]
    )


def get_s3_client():
    global _s3_client
    if _s3_client is not None:
        return _s3_client

    if not _s3_configured():
        return None

    _s3_client = boto3.client(
        "s3",
        region_name=settings.S3_REGION,
        endpoint_url=_build_endpoint(settings.S3_ENDPOINT),
        aws_access_key_id=settings.S3_ACCESS_KEY_ID,
        aws_secret_access_key=settings.S3_SECRET_ACCESS_KEY,
        config=Config(signature_version="s3v4", s3={"addressing_style": "path"}),
    )
    return _s3_client


def presign_get_object(key: str | None) -> str | None:
    if not key:
        return None

    client = get_s3_client()
    if client is None:
        return None

    try:
        return client.generate_presigned_url(
            "get_object",
            Params={"Bucket": settings.S3_BUCKET, "Key": key},
            ExpiresIn=settings.S3_PRESIGN_EXPIRES_SECONDS,
        )
    except Exception:
        logger.exception("Failed to generate presigned URL for key %s", key)
        return None
