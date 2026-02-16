from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.user import User


def get_user_by_id(db: Session, user_id: str) -> User | None:
    return db.get(User, user_id)


def ensure_user(db: Session, user_id: str) -> User:
    user = get_user_by_id(db, user_id)
    if user is not None:
        return user

    user = User(id=user_id)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
