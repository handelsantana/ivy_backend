"""add cover_image_key to articles

Revision ID: 0002_add_cover_image_key
Revises: 0001_create_articles
Create Date: 2026-02-11 00:00:00.000000
"""

from alembic import op
import sqlalchemy as sa

revision = "0002_add_cover_image_key"
down_revision = "0001_create_articles"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "articles",
        sa.Column("cover_image_key", sa.String(length=1024), nullable=True),
    )
    op.drop_column("articles", "cover_image_url")


def downgrade() -> None:
    op.add_column(
        "articles",
        sa.Column("cover_image_url", sa.String(length=1024), nullable=True),
    )
    op.drop_column("articles", "cover_image_key")
