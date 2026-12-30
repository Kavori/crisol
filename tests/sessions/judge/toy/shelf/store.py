"""Reads and writes the reading list."""

import json
import os
from datetime import date

DEFAULT_FILE = "shelf.json"


def load(path=DEFAULT_FILE):
    """Return the list of books, or an empty list when the file does not exist."""
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def save(books, path=DEFAULT_FILE):
    """Write the list of books."""
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(books, handle, indent=2)


def add(books, title, author, today=None):
    """Add a book and return it. Ids start at 1 and are never reused."""
    next_id = max((book["id"] for book in books), default=0) + 1
    book = {"id": next_id, "title": title, "author": author, "status": "unread",
            "added": (today or date.today()).isoformat()}
    books.append(book)
    return book


def mark_read(books, book_id):
    """Mark a book as read; return False when no book has that id."""
    for book in books:
        if book["id"] == book_id:
            book["status"] = "read"
            return True
    return False
