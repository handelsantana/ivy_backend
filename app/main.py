from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.api import router as api_router
from app.core.config import settings

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
)


@app.middleware("http")
async def attach_request_user(request: Request, call_next):
    user_id = request.headers.get("X-User-Id")
    request.state.user = {"id": user_id.strip()} if user_id and user_id.strip() else None
    return await call_next(request)

if settings.cors_origins_list:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/", tags=["health"])
def health_check() -> dict:
    return {"status": "ok"}


if settings.ENABLE_SCALAR:
    try:
        from scalar_fastapi import get_scalar_api_reference
    except ImportError:
        get_scalar_api_reference = None

    if get_scalar_api_reference:
        @app.get("/scalar", include_in_schema=False)
        def scalar_ui():
            return get_scalar_api_reference(
                openapi_url=app.openapi_url,
                title=f"{settings.PROJECT_NAME} - Scalar",
                scalar_proxy_url=settings.SCALAR_PROXY_URL or None,
            )
