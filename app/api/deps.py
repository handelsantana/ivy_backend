from collections.abc import Generator

from fastapi import Security
from fastapi.security import APIKeyHeader
from sqlalchemy.orm import Session

from app.core.security import require_admin_api_key
from app.db.session import SessionLocal

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_admin_api_key(api_key: str | None = Security(api_key_header)) -> str:
    require_admin_api_key(api_key)
    return api_key
