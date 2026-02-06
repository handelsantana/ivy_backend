from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.article import ArticleStatus


class ArticleBase(BaseModel):
    title: str
    slug: str | None = None
    content: str
    summary: str | None = None
    cover_image_url: str | None = None
    status: ArticleStatus = ArticleStatus.draft
    published_at: datetime | None = None
    author: str | None = None
    tags: list[str] = Field(default_factory=list)


class ArticleCreate(ArticleBase):
    pass


class ArticleUpdate(BaseModel):
    title: str | None = None
    slug: str | None = None
    content: str | None = None
    summary: str | None = None
    cover_image_url: str | None = None
    status: ArticleStatus | None = None
    published_at: datetime | None = None
    author: str | None = None
    tags: list[str] | None = None


class ArticleOut(ArticleBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime


class ArticleList(BaseModel):
    items: list[ArticleOut]
    total: int
    skip: int
    limit: int
