"""In-memory storage for blog posts."""
from dataclasses import dataclass, field
from datetime import datetime, timezone

MAX_BODY_LENGTH = 280


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@dataclass
class Post:
    """A single blog post."""

    id: int
    author: str
    body: str
    created: str = field(default_factory=_now)


class PostStore:
    """Keeps posts in memory. Good enough for a lab demo."""

    def __init__(self):
        self._posts = {}
        self._next_id = 1

    def add(self, author, body):
        """Create a post. Raises ValueError on bad input."""
        author = (author or "").strip()
        body = (body or "").strip()
        if not author:
            raise ValueError("author is required")
        if not body:
            raise ValueError("body is required")
        if len(body) > MAX_BODY_LENGTH:
            raise ValueError(f"body is longer than {MAX_BODY_LENGTH} characters")
        post = Post(id=self._next_id, author=author, body=body)
        self._posts[post.id] = post
        self._next_id += 1
        return post

    def all(self):
        """All posts, newest first."""
        return sorted(self._posts.values(), key=lambda p: p.id, reverse=True)

    def get(self, post_id):
        """Return a post or None."""
        return self._posts.get(post_id)

    def delete(self, post_id):
        """Delete a post. Returns True if it existed."""
        return self._posts.pop(post_id, None) is not None

    def search(self, term):
        """Case-insensitive search in post bodies."""
        term = term.lower()
        return [p for p in self.all() if term in p.body.lower()]
