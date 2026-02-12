# Ivy Blog API (FastAPI)

Backend for a blog with article CRUD, PostgreSQL, and Alembic migrations.

## Quickstart (Docker)

1. Create `.env` from `.env.example` and update `ADMIN_API_KEY`.
2. Start services:

```bash
docker compose up --build
```

3. Run migrations:

```bash
docker compose exec api alembic upgrade head
```

API will be available at `http://localhost:8000`.
Scalar UI will be available at `http://localhost:8000/scalar`.

## Local Run (without Docker)

1. Create a virtualenv and install dependencies:

```bash
pip install -r requirements.txt
```

2. Set `DATABASE_URL` and `ADMIN_API_KEY` in `.env`.
3. Run migrations:

```bash
alembic upgrade head
```

4. Start the API:

```bash
uvicorn app.main:app --reload
```

## Authentication (Admin)

Write operations require the admin API key via header:

```
X-API-Key: <your_admin_key>
```

## Endpoints (v1)

- `GET /api/v1/articles` List published articles
- `GET /api/v1/articles/{slug}` Get published article by slug
- `POST /api/v1/articles` Create article (admin)
- `PATCH /api/v1/articles/{slug}` Update article (admin)
- `DELETE /api/v1/articles/{slug}` Delete article (admin)

## Notes

- `tags` are stored as JSON for flexibility.
- `published_at` is auto-set when status becomes `published`.
- CORS can be configured with `CORS_ORIGINS` as a comma-separated list.
- Cover images are stored as S3 object keys; the API returns a presigned URL on read.
- S3 settings: `S3_ENDPOINT`, `S3_REGION`, `S3_BUCKET`, `S3_ACCESS_KEY_ID`, `S3_SECRET_ACCESS_KEY`, `S3_PRESIGN_EXPIRES_SECONDS`.
