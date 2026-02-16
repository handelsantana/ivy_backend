from fastapi import APIRouter, Depends, HTTPException, status as http_status
from sqlalchemy.orm import Session

from app.api.deps import get_admin_api_key, get_db
from app.core.s3 import presign_get_object
from app.crud import article as crud_article
from app.crud import user as crud_user
from app.models.article import Article
from app.schemas.article import ArticleCreate, ArticleOut, N8NArticleCreate

router = APIRouter()

N8N_SOURCE = "IVY-ADM"


def _article_to_out(article: Article) -> ArticleOut:
    cover_image_url = presign_get_object(article.cover_image_key)
    return ArticleOut.model_validate(article).model_copy(update={"cover_image_url": cover_image_url})


@router.post("/articles", response_model=ArticleOut, status_code=http_status.HTTP_201_CREATED)
def create_article_from_n8n(
    *,
    db: Session = Depends(get_db),
    payload: N8NArticleCreate,
    _api_key: str = Depends(get_admin_api_key),
) -> ArticleOut:
    user = crud_user.get_user_by_id(db, payload.author_id)
    if user is None:
        raise HTTPException(
            status_code=http_status.HTTP_400_BAD_REQUEST,
            detail="author_id does not exist",
        )

    article_in = ArticleCreate(
        title=payload.title,
        content=payload.content,
        image_url=payload.image_url,
    )
    article = crud_article.create_article(
        db,
        obj_in=article_in,
        author_id=user.id,
        source=N8N_SOURCE,
    )
    return _article_to_out(article)
