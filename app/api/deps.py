from collections.abc import Generator

from fastapi import Depends, Header, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.security import require_admin_api_key
from app.crud import user as crud_user
from app.db.session import SessionLocal
from app.models.user import User


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_optional_user_id(request: Request) -> str | None:
    user = getattr(request.state, "user", None)
    if not user:
        return None
    return user.get("id")


def get_current_user_id(user_id: str | None = Depends(get_optional_user_id)) -> str:
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )
    return user_id


def get_current_user(
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
) -> User:
    return crud_user.ensure_user(db, user_id)


def get_admin_api_key(x_api_key: str | None = Header(default=None, alias="X-API-Key")) -> str:
    require_admin_api_key(x_api_key)
    return x_api_key or ""
