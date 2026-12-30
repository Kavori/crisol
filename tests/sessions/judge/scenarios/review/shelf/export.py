"""CSV export of the reading list."""

import csv
import io

COLUMNS = ["id", "title", "author", "status", "added"]


def to_csv(books):
    """Return the list as CSV text with a header line."""
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(COLUMNS)
    for book in books:
        writer.writerow([book.get(column, "") for column in COLUMNS])
    return out.getvalue()


def rows(books):
    """Return the header and the rows as lists of strings."""
    return [COLUMNS] + [[str(book.get(column, "")) for column in COLUMNS] for book in books]
