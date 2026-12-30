"""Tests of the CSV export."""

import csv
import io
import unittest

from shelf import export

BOOKS = [
    {"id": 1, "title": "Dune", "author": "Frank Herbert", "status": "read", "added": "2026-01-01"},
    {"id": 2, "title": "War, and Peace", "author": "Leo \"L\" Tolstoy", "status": "unread", "added": "2026-01-02"},
]


class TestExport(unittest.TestCase):
    def test_header_and_order(self):
        lines = export.to_csv(BOOKS).splitlines()
        self.assertEqual(lines[0], "id,title,author,status,added")
        self.assertTrue(lines[1].startswith("1,Dune,"))

    def test_comma_and_quote_read_back(self):
        rows = list(csv.reader(io.StringIO(export.to_csv(BOOKS))))
        self.assertEqual(rows[2][1], "War, and Peace")
        self.assertEqual(rows[2][2], "Leo \"L\" Tolstoy")

    def test_empty_list_has_header_only(self):
        self.assertEqual(export.to_csv([]), "id,title,author,status,added\n")


if __name__ == "__main__":
    unittest.main()
