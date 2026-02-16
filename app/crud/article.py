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
    author_id: str | None,
    status: ArticleStatus | None,
    tag: str | None,
    skip: int,
    limit: int,
    published_only: bool = False,
) -> tuple[list[Article], int]:
    query = select(Article)
    count_query = select(func.count()).select_from(Article)

    if author_id:
        query = query.where(Article.author_id == author_id)
        count_query = count_query.where(Article.author_id == author_id)
    elif published_only and status is None:
        query = query.where(Article.status == ArticleStatus.published)
        count_query = count_query.where(Article.status == ArticleStatus.published)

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


def get_article_by_id(db: Session, article_id: int) -> Article | None:
    return db.get(Article, article_id)


def get_article_by_slug(db: Session, slug: str) -> Article | None:
    return db.scalars(select(Article).where(Article.slug == slug)).first()


def get_article_by_ref(db: Session, article_ref: str) -> Article | None:
    if article_ref.isdigit():
        return get_article_by_id(db, int(article_ref))
    return get_article_by_slug(db, article_ref)


def get_owned_article(db: Session, *, article_ref: str, author_id: str) -> Article | None:
    query = select(Article).where(Article.author_id == author_id)

    if article_ref.isdigit():
        query = query.where(Article.id == int(article_ref))
    else:
        query = query.where(Article.slug == article_ref)

    return db.scalars(query).first()


def create_article(
    db: Session,
    *,
    obj_in: ArticleCreate,
    author_id: str,
    source: str,
) -> Article:
    data = obj_in.model_dump()
    base_slug = data.get("slug") or _slugify(data["title"])
    data["slug"] = _unique_slug(db, base_slug)
    data["status"] = ArticleStatus.draft
    data["published_at"] = None
    data["author_id"] = author_id
    data["source"] = source
    data["author"] = data.get("author") or author_id

    article = Article(**data)
    db.add(article)
    db.commit()
    db.refresh(article)
    return article


def update_article(db: Session, db_obj: Article, obj_in: ArticleUpdate) -> Article:
    data = obj_in.model_dump(exclude_unset=True)
    for field, value in data.items():
        setattr(db_obj, field, value)

    db_obj.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(db_obj)
    return db_obj


def publish_article(db: Session, db_obj: Article) -> Article:
    if db_obj.status == ArticleStatus.published:
        return db_obj

    now = datetime.now(timezone.utc)
    db_obj.status = ArticleStatus.published
    if db_obj.published_at is None:
        db_obj.published_at = now
    db_obj.updated_at = now
    db.commit()
    db.refresh(db_obj)
    return db_obj


def delete_article(db: Session, db_obj: Article) -> None:
    db.delete(db_obj)
    db.commit()
