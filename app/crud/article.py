from __future__ import annotations

from datetime import datetime, timezone
import re
import unicodedata

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.article import Article, ArticleStatus
from app.schemas.article import ArticleCreate, ArticleUpdate


def _slugify(value: str) -> str:
    value = unicodedata.normalize("NFKD", value)
    value = value.encode("ascii", "ignore").decode("ascii")
    value = re.sub(r"[^a-zA-Z0-9]+", "-", value).strip("-").lower()
    return value or "article"


def _unique_slug(db: Session, base_slug: str, exclude_id: int | None = None) -> str:
    slug = base_slug
    counter = 1
    while True:
        stmt = select(Article.id).where(Article.slug == slug)
        if exclude_id is not None:
            stmt = stmt.where(Article.id != exclude_id)
        if db.scalar(stmt) is None:
            return slug
        slug = f"{base_slug}-{counter}"
        counter += 1


def list_articles(
    db: Session,
    *,
    status: ArticleStatus | None,
    tag: str | None,
    skip: int,
    limit: int,
) -> tuple[list[Article], int]:
    query = select(Article)
    count_query = select(func.count()).select_from(Article)

    if status is not None:
        query = query.where(Article.status == status)
        count_query = count_query.where(Article.status == status)

    if tag:
        query = query.where(Article.tags.contains([tag]))
        count_query = count_query.where(Article.tags.contains([tag]))

    query = query.order_by(Article.published_at.desc(), Article.created_at.desc())
    query = query.offset(skip).limit(limit)

    items = db.scalars(query).all()
    total = db.scalar(count_query) or 0
    return items, total


def get_article_by_slug(db: Session, slug: str) -> Article | None:
    return db.scalars(select(Article).where(Article.slug == slug)).first()


def create_article(db: Session, obj_in: ArticleCreate) -> Article:
    data = obj_in.model_dump()
    base_slug = data.get("slug") or _slugify(data["title"])
    data["slug"] = _unique_slug(db, base_slug)

    if data.get("status") == ArticleStatus.published and not data.get("published_at"):
        data["published_at"] = datetime.now(timezone.utc)

    article = Article(**data)
    db.add(article)
    db.commit()
    db.refresh(article)
    return article


def update_article(db: Session, db_obj: Article, obj_in: ArticleUpdate) -> Article:
    data = obj_in.model_dump(exclude_unset=True)

    if "slug" in data and data["slug"]:
        data["slug"] = _unique_slug(db, data["slug"], exclude_id=db_obj.id)

    if "tags" in data and data["tags"] is None:
        data["tags"] = []

    if data.get("status") == ArticleStatus.published and not data.get("published_at"):
        if not db_obj.published_at:
            data["published_at"] = datetime.now(timezone.utc)

    for field, value in data.items():
        setattr(db_obj, field, value)

    db.commit()
    db.refresh(db_obj)
    return db_obj


def delete_article(db: Session, db_obj: Article) -> None:
    db.delete(db_obj)
    db.commit()
