from __future__ import annotations

import time

from fastapi.testclient import TestClient


def _create_article(client: TestClient, *, user_id: str, title: str = "Title", content: str = "Body") -> dict:
    response = client.post(
        "/api/v1/articles",
        headers={"X-User-Id": user_id},
        json={"title": title, "content": content},
    )
    assert response.status_code == 201
    return response.json()


def test_user_cannot_access_article_from_another_user(client: TestClient) -> None:
    article = _create_article(client, user_id="user-a", title="Private draft")

    response = client.get(
        f"/api/v1/articles/{article['id']}",
        headers={"X-User-Id": "user-b"},
    )

    assert response.status_code == 404


def test_publish_sets_published_at_only_once(client: TestClient) -> None:
    article = _create_article(client, user_id="publisher", title="Publish me")

    first_publish = client.post(
        f"/api/v1/articles/{article['id']}/publish",
        headers={"X-User-Id": "publisher"},
    )
    assert first_publish.status_code == 200
    first_body = first_publish.json()
    assert first_body["status"] == "published"
    assert first_body["published_at"] is not None

    second_publish = client.post(
        f"/api/v1/articles/{article['id']}/publish",
        headers={"X-User-Id": "publisher"},
    )
    assert second_publish.status_code == 200
    second_body = second_publish.json()

    assert second_body["published_at"] == first_body["published_at"]


def test_edit_updates_updated_at(client: TestClient) -> None:
    article = _create_article(client, user_id="editor", title="Original", content="Original content")

    original_updated_at = article["updated_at"]
    time.sleep(0.02)

    response = client.patch(
        f"/api/v1/articles/{article['id']}",
        headers={"X-User-Id": "editor"},
        json={"title": "Updated title", "content": "Updated content"},
    )
    assert response.status_code == 200
    body = response.json()

    assert body["title"] == "Updated title"
    assert body["content"] == "Updated content"
    assert body["updated_at"] != original_updated_at


def test_n8n_integration_creates_draft_with_owner(client: TestClient) -> None:
    _create_article(client, user_id="n8n-author", title="Seed")

    response = client.post(
        "/api/v1/integrations/n8n/articles",
        headers={"X-API-Key": "test-admin-key"},
        json={
            "title": "Created by n8n",
            "content": "Automation body",
            "authorId": "n8n-author",
            "imageUrl": "https://cdn.example.com/image.png",
            "source": "something-else",
        },
    )
    assert response.status_code == 201
    body = response.json()

    assert body["status"] == "draft"
    assert body["author_id"] == "n8n-author"
    assert body["source"] == "IVY-ADM"
    assert body["published_at"] is None
