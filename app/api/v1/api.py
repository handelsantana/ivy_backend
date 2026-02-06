from fastapi import APIRouter

from app.api.v1.endpoints import articles

router = APIRouter()
router.include_router(articles.router, prefix="/articles", tags=["articles"])
