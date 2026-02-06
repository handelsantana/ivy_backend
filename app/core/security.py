import hmac
from fastapi import HTTPException, status

from app.core.config import settings


def is_admin_api_key(api_key: str | None) -> bool:
    if not api_key:
        return False
    return hmac.compare_digest(api_key, settings.ADMIN_API_KEY)


def require_admin_api_key(api_key: str | None) -> None:
    if not is_admin_api_key(api_key):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
        )
