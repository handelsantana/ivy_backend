from fastapi import APIRouter

from app.api.v1.endpoints import articles, integrations_n8n

router = APIRouter()
router.include_router(articles.router, prefix="/articles", tags=["articles"])
router.include_router(
    integrations_n8n.router,
    prefix="/integrations/n8n",
    tags=["integrations"],
)
