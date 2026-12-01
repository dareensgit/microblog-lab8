"""HTTP routes."""
from dataclasses import asdict

from flask import Blueprint, current_app, jsonify, request

from app.utils import truncate, word_count

bp = Blueprint("posts", __name__)


def _store():
    return current_app.config["STORE"]


def _serialize(post):
    data = asdict(post)
    data["preview"] = truncate(post.body)
    data["words"] = word_count(post.body)
    return data


@bp.get("/health")
def health():
    """Liveness check."""
    return jsonify(status="ok")


@bp.get("/posts")
def list_posts():
    """List posts, optionally filtered with ?q=term."""
    term = request.args.get("q")
    posts = _store().search(term) if term else _store().all()
    return jsonify([_serialize(p) for p in posts])


@bp.post("/posts")
def create_post():
    """Create a post from a JSON body {author, body}."""
    payload = request.get_json(silent=True) or {}
    try:
        post = _store().add(payload.get("author"), payload.get("body"))
    except ValueError as err:
        return jsonify(error=str(err)), 400
    return jsonify(_serialize(post)), 201


@bp.get("/posts/<int:post_id>")
def get_post(post_id):
    """Fetch a single post."""
    post = _store().get(post_id)
    if post is None:
        return jsonify(error="not found"), 404
    return jsonify(_serialize(post))


@bp.delete("/posts/<int:post_id>")
def delete_post(post_id):
    """Delete a post."""
    if not _store().delete(post_id):
        return jsonify(error="not found"), 404
    return "", 204
