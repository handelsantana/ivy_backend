from fastapi import APIRouter, Depends, HTTPException, Security, status as http_status
from sqlalchemy.orm import Session

from app.api.deps import api_key_header, get_admin_api_key, get_db
from app.core.security import is_admin_api_key
from app.crud import article as crud_article
from app.models.article import ArticleStatus
from app.schemas.article import ArticleCreate, ArticleList, ArticleOut, ArticleUpdate

router = APIRouter()

MAX_LIMIT = 100


@router.get("/", response_model=ArticleList)
def list_articles(
    *,
    db: Session = Depends(get_db),
    api_key: str | None = Security(api_key_header),
    status: ArticleStatus | None = None,
    tag: str | None = None,
    skip: int = 0,
    limit: int = 20,
) -> ArticleList:
    is_admin = is_admin_api_key(api_key)

    if status and status != ArticleStatus.published and not is_admin:
        raise HTTPException(
            status_code=http_status.HTTP_403_FORBIDDEN,
            detail="Admin API key required for non-published articles",
        )

    if not is_admin:
        status = ArticleStatus.published

    skip = max(skip, 0)
    limit = min(max(limit, 1), MAX_LIMIT)

    items, total = crud_article.list_articles(
        db,
        status=status,
        tag=tag,
        skip=skip,
        limit=limit,
    )
    return ArticleList(items=items, total=total, skip=skip, limit=limit)


@router.get("/{slug}", response_model=ArticleOut)
def get_article(
    *,
    slug: str,
    db: Session = Depends(get_db),
    api_key: str | None = Security(api_key_header),
) -> ArticleOut:
    article = crud_article.get_article_by_slug(db, slug)
    if not article:
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="Article not found")

    if article.status != ArticleStatus.published and not is_admin_api_key(api_key):
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="Article not found")

    return article


@router.post("/", response_model=ArticleOut, status_code=http_status.HTTP_201_CREATED)
def create_article(
    *,
    db: Session = Depends(get_db),
    _: str = Depends(get_admin_api_key),
    article_in: ArticleCreate,
) -> ArticleOut:
    return crud_article.create_article(db, article_in)


@router.patch("/{slug}", response_model=ArticleOut)
def update_article(
    *,
    db: Session = Depends(get_db),
    _: str = Depends(get_admin_api_key),
    slug: str,
    article_in: ArticleUpdate,
) -> ArticleOut:
    article = crud_article.get_article_by_slug(db, slug)
    if not article:
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="Article not found")

    return crud_article.update_article(db, article, article_in)


@router.delete("/{slug}", status_code=http_status.HTTP_204_NO_CONTENT)
def delete_article(
    *,
    db: Session = Depends(get_db),
    _: str = Depends(get_admin_api_key),
    slug: str,
) -> None:
    article = crud_article.get_article_by_slug(db, slug)
    if not article:
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="Article not found")

    crud_article.delete_article(db, article)
    return None
