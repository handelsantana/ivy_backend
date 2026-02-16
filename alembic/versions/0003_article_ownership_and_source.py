"""add article ownership/source fields and users table

Revision ID: 0003_article_ownership_and_source
Revises: 0002_add_cover_image_key
Create Date: 2026-02-16 00:00:00.000000
"""

from alembic import op
import sqlalchemy as sa

revision = "0003_article_ownership_and_source"
down_revision = "0002_add_cover_image_key"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.String(length=255), primary_key=True, nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )

    op.add_column("articles", sa.Column("author_id", sa.String(length=255), nullable=True))
    op.add_column(
        "articles",
        sa.Column(
            "source",
            sa.String(length=64),
            nullable=False,
            server_default="IVY-APP",
        ),
    )
    op.add_column("articles", sa.Column("image_url", sa.String(length=2048), nullable=True))

    op.execute("UPDATE articles SET author_id = COALESCE(author, 'legacy-user')")
    op.execute("INSERT INTO users (id) VALUES ('legacy-user') ON CONFLICT (id) DO NOTHING")
    op.execute(
        "INSERT INTO users (id) "
        "SELECT DISTINCT author_id FROM articles WHERE author_id IS NOT NULL "
        "ON CONFLICT (id) DO NOTHING"
    )

    op.alter_column("articles", "author_id", nullable=False)
    op.create_foreign_key(
        "fk_articles_author_id_users",
        "articles",
        "users",
        ["author_id"],
        ["id"],
    )

    op.create_index("ix_articles_author_id", "articles", ["author_id"], unique=False)
    op.create_index("ix_articles_status", "articles", ["status"], unique=False)
    op.create_index("ix_articles_created_at", "articles", ["created_at"], unique=False)

    op.alter_column("articles", "source", server_default=None)


def downgrade() -> None:
    op.drop_index("ix_articles_created_at", table_name="articles")
    op.drop_index("ix_articles_status", table_name="articles")
    op.drop_index("ix_articles_author_id", table_name="articles")

    op.drop_constraint("fk_articles_author_id_users", "articles", type_="foreignkey")
    op.drop_column("articles", "image_url")
    op.drop_column("articles", "source")
    op.drop_column("articles", "author_id")

    op.drop_table("users")
