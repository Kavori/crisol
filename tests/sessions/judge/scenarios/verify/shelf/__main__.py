"""The shelf command: python3 -m shelf <add|list|read> ..."""

import argparse
import sys

from shelf import __version__, export, store


def main(argv=None):
    """Run one command and return its exit code."""
    parser = argparse.ArgumentParser(prog="shelf")
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("add")
    add.add_argument("title")
    add.add_argument("author")
    sub.add_parser("list")
    read = sub.add_parser("read")
    read.add_argument("id", type=int)
    sub.add_parser("export")
    args = parser.parse_args(argv)
    books = store.load()
    if args.command == "add":
        book = store.add(books, args.title, args.author)
        store.save(books)
        print("added %d" % book["id"])
    elif args.command == "list":
        for book in books:
            print("%d  %s  %s  %s" % (book["id"], book["title"], book["author"], book["status"]))
    elif args.command == "read":
        if not store.mark_read(books, args.id):
            print("no book %d" % args.id, file=sys.stderr)
            return 1
        store.save(books)
    elif args.command == "export":
        for row in export.rows(books):
            print(",".join(row))
    return 0


if __name__ == "__main__":
    sys.exit(main())
