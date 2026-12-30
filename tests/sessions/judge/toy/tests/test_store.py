"""Tests of the store."""

import unittest
from datetime import date

from shelf import store


class TestStore(unittest.TestCase):
    def test_ids_are_not_reused(self):
        books = []
        store.add(books, "A", "X", date(2026, 1, 1))
        store.add(books, "B", "Y", date(2026, 1, 2))
        books.pop(0)
        self.assertEqual(store.add(books, "C", "Z")["id"], 3)

    def test_mark_read_unknown_id(self):
        self.assertFalse(store.mark_read([], 7))


if __name__ == "__main__":
    unittest.main()
