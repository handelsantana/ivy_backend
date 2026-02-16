from __future__ import annotations

from datetime import datetime
from urllib.parse import urlparse

from pydantic import AliasChoices, BaseModel, ConfigDict, Field, field_validator

from app.models.article import ArticleStatus


def _validate_non_empty(value: str, field_name: str) -> str:
    clean = value.strip()
    if not clean:
        raise ValueError(f"{field_name} cannot be empty")
    return clean


def _validate_optional_url(value: str | None) -> str | None:
    if value is None:
        return None

    clean = value.strip()
    if not clean:
        return None

    parsed = urlparse(clean)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("image_url must be a valid URL")
    return clean


class ArticleCreate(BaseModel):
    title: str
    content: str
    slug: str | None = None
    summary: str | None = None
    image_url: str | None = Field(default=None, validation_alias=AliasChoices("image_url", "imageUrl"))
    cover_image_key: str | None = None
    tags: list[str] = Field(default_factory=list)

    @field_validator("title")
    @classmethod
    def title_not_empty(cls, value: str) -> str:
        return _validate_non_empty(value, "title")

    @field_validator("content")
    @classmethod
    def content_not_empty(cls, value: str) -> str:
        return _validate_non_empty(value, "content")

    @field_validator("image_url")
    @classmethod
    def image_url_is_valid(cls, value: str | None) -> str | None:
        return _validate_optional_url(value)


class ArticleUpdate(BaseModel):
    title: str | None = None
    content: str | None = None
    image_url: str | None = Field(default=None, validation_alias=AliasChoices("image_url", "imageUrl"))
    cover_image_key: str | None = None

    @field_validator("title")
    @classmethod
    def title_not_empty(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return _validate_non_empty(value, "title")

    @field_validator("content")
    @classmethod
    def content_not_empty(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return _validate_non_empty(value, "content")

    @field_validator("image_url")
    @classmethod
    def image_url_is_valid(cls, value: str | None) -> str | None:
        return _validate_optional_url(value)


class N8NArticleCreate(BaseModel):
    title: str
    content: str
    image_url: str | None = Field(default=None, validation_alias=AliasChoices("image_url", "imageUrl"))
    author_id: str = Field(validation_alias=AliasChoices("author_id", "authorId"))
    source: str | None = None

    @field_validator("title")
    @classmethod
    def title_not_empty(cls, value: str) -> str:
        return _validate_non_empty(value, "title")

    @field_validator("content")
    @classmethod
    def content_not_empty(cls, value: str) -> str:
        return _validate_non_empty(value, "content")

    @field_validator("author_id")
    @classmethod
    def author_id_not_empty(cls, value: str) -> str:
        return _validate_non_empty(value, "author_id")

    @field_validator("image_url")
    @classmethod
    def image_url_is_valid(cls, value: str | None) -> str | None:
        return _validate_optional_url(value)


class ArticleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    slug: str
    content: str
    summary: str | None = None
    image_url: str | None = None
    cover_image_key: str | None = None
    cover_image_url: str | None = None
    source: str
    author_id: str
    # Legacy field maintained in output compatibility.
    author: str | None = None
    status: ArticleStatus
    published_at: datetime | None
    tags: list[str] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class ArticleList(BaseModel):
    items: list[ArticleOut]
    total: int
    skip: int
    limit: int
