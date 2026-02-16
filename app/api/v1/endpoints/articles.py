from fastapi import APIRouter, Depends, HTTPException, status as http_status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db, get_optional_user_id
from app.core.s3 import presign_get_object
from app.crud import article as crud_article
from app.models.article import Article, ArticleStatus
from app.models.user import User
from app.schemas.article import ArticleCreate, ArticleList, ArticleOut, ArticleUpdate

router = APIRouter()

MAX_LIMIT = 100
USER_SOURCE = "IVY-APP"


def _article_to_out(article: Article) -> ArticleOut:
    cover_image_url = presign_get_object(article.cover_image_key)
    return ArticleOut.model_validate(article).model_copy(update={"cover_image_url": cover_image_url})


def _get_owned_article_or_404(db: Session, article_ref: str, user: User) -> Article:
    article = crud_article.get_owned_article(db, article_ref=article_ref, author_id=user.id)
    if article is None:
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="Article not found")
    return article


def _update_owned_article(
    *,
    db: Session,
    article_ref: str,
    user: User,
    article_in: ArticleUpdate,
) -> ArticleOut:
    article = _get_owned_article_or_404(db, article_ref, user)
    article = crud_article.update_article(db, article, article_in)
    return _article_to_out(article)


@router.get("/", response_model=ArticleList)
def list_articles(
    *,
    db: Session = Depends(get_db),
    status: ArticleStatus | None = None,
    tag: str | None = None,
    skip: int = 0,
    limit: int = 20,
    optional_user_id: str | None = Depends(get_optional_user_id),
) -> ArticleList:
    skip = max(skip, 0)
    limit = min(max(limit, 1), MAX_LIMIT)

    if optional_user_id:
        items, total = crud_article.list_articles(
            db,
            author_id=optional_user_id,
            status=status,
            tag=tag,
            skip=skip,
            limit=limit,
        )
    else:
        public_status = status or ArticleStatus.published
        if public_status != ArticleStatus.published:
            raise HTTPException(
                status_code=http_status.HTTP_401_UNAUTHORIZED,
                detail="Authentication required for draft articles",
            )
        items, total = crud_article.list_articles(
            db,
            author_id=None,
            status=public_status,
            tag=tag,
            skip=skip,
            limit=limit,
            published_only=True,
        )

    items_out = [_article_to_out(article) for article in items]
    return ArticleList(items=items_out, total=total, skip=skip, limit=limit)


@router.post("/", response_model=ArticleOut, status_code=http_status.HTTP_201_CREATED)
def create_article(
    *,
    db: Session = Depends(get_db),
    article_in: ArticleCreate,
    current_user: User = Depends(get_current_user),
) -> ArticleOut:
    article = crud_article.create_article(
        db,
        obj_in=article_in,
        author_id=current_user.id,
        source=USER_SOURCE,
    )
    return _article_to_out(article)


@router.post("/{article_id}/publish", response_model=ArticleOut)
def publish_article(
    *,
    article_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ArticleOut:
    article = _get_owned_article_or_404(db, str(article_id), current_user)
    article = crud_article.publish_article(db, article)
    return _article_to_out(article)


@router.get("/{article_id}/preview", response_model=ArticleOut)
def preview_article(
    *,
    article_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ArticleOut:
    article = _get_owned_article_or_404(db, str(article_id), current_user)
    return _article_to_out(article)


@router.get("/{article_ref}", response_model=ArticleOut)
def get_article(
    *,
    article_ref: str,
    db: Session = Depends(get_db),
    optional_user_id: str | None = Depends(get_optional_user_id),
) -> ArticleOut:
    if optional_user_id:
        article = crud_article.get_owned_article(db, article_ref=article_ref, author_id=optional_user_id)
        if article is None:
            raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="Article not found")
        return _article_to_out(article)

    article = crud_article.get_article_by_ref(db, article_ref)
    if article is None or article.status != ArticleStatus.published:
        raise HTTPException(status_code=http_status.HTTP_404_NOT_FOUND, detail="Article not found")
    return _article_to_out(article)


@router.patch("/{article_ref}", response_model=ArticleOut)
def update_article(
    *,
    db: Session = Depends(get_db),
    article_ref: str,
    article_in: ArticleUpdate,
    current_user: User = Depends(get_current_user),
) -> ArticleOut:
    return _update_owned_article(db=db, article_ref=article_ref, user=current_user, article_in=article_in)


@router.put("/{article_ref}", response_model=ArticleOut)
def replace_article(
    *,
    db: Session = Depends(get_db),
    article_ref: str,
    article_in: ArticleUpdate,
    current_user: User = Depends(get_current_user),
) -> ArticleOut:
    return _update_owned_article(db=db, article_ref=article_ref, user=current_user, article_in=article_in)


@router.delete("/{article_ref}", status_code=http_status.HTTP_204_NO_CONTENT)
def delete_article(
    *,
    db: Session = Depends(get_db),
    article_ref: str,
    current_user: User = Depends(get_current_user),
) -> None:
    article = _get_owned_article_or_404(db, article_ref, current_user)
    crud_article.delete_article(db, article)
    return None
