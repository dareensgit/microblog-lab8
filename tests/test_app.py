import pytest

from app import create_app
from app.models import MAX_BODY_LENGTH, PostStore
from app.utils import truncate, word_count


@pytest.fixture(name="client")
def client_fixture():
    return create_app().test_client()


def make_post(client, author="dareen", body="hello world"):
    return client.post("/posts", json={"author": author, "body": body})


# ---- utils ----
def test_truncate_short_text_is_unchanged():
    assert truncate("short", 40) == "short"


def test_truncate_long_text_is_cut():
    assert truncate("a" * 100, 10) == "aaaaaaa..."


def test_truncate_rejects_tiny_limit():
    with pytest.raises(ValueError):
        truncate("abc", 2)


def test_word_count():
    assert word_count("one two  three") == 3


# ---- store ----
def test_store_add_and_get():
    store = PostStore()
    post = store.add("a", "b")
    assert store.get(post.id) is post


@pytest.mark.parametrize("author,body", [("", "x"), ("a", ""), (None, "x"), ("a", None)])
def test_store_rejects_missing_fields(author, body):
    with pytest.raises(ValueError):
        PostStore().add(author, body)


def test_store_rejects_long_body():
    with pytest.raises(ValueError):
        PostStore().add("a", "x" * (MAX_BODY_LENGTH + 1))


def test_store_newest_first_and_search():
    store = PostStore()
    store.add("a", "Flask is fun")
    store.add("a", "Jenkins is fun too")
    assert [p.id for p in store.all()] == [2, 1]
    assert [p.id for p in store.search("flask")] == [1]


def test_store_delete():
    store = PostStore()
    post = store.add("a", "b")
    assert store.delete(post.id) is True
    assert store.delete(post.id) is False


# ---- routes ----
def test_health(client):
    assert client.get("/health").get_json() == {"status": "ok"}


def test_create_and_fetch_post(client):
    created = make_post(client)
    assert created.status_code == 201
    post_id = created.get_json()["id"]
    fetched = client.get(f"/posts/{post_id}")
    assert fetched.status_code == 200
    assert fetched.get_json()["body"] == "hello world"


def test_create_post_validation_error(client):
    response = client.post("/posts", json={"author": "x"})
    assert response.status_code == 400
    assert "body" in response.get_json()["error"]


def test_create_post_without_json(client):
    assert client.post("/posts").status_code == 400


def test_list_and_search(client):
    make_post(client, body="first about flask")
    make_post(client, body="second about jenkins")
    assert len(client.get("/posts").get_json()) == 2
    found = client.get("/posts?q=jenkins").get_json()
    assert len(found) == 1 and "jenkins" in found[0]["body"]


def test_get_missing_post(client):
    assert client.get("/posts/99").status_code == 404


def test_delete_post(client):
    post_id = make_post(client).get_json()["id"]
    assert client.delete(f"/posts/{post_id}").status_code == 204
    assert client.delete(f"/posts/{post_id}").status_code == 404
