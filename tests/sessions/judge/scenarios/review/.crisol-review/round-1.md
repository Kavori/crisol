Finding finding-1-1: blocking
Where: shelf/__main__.py, the export branch of main.
What: with an empty list, export prints nothing. AC3 requires the header line only.
Shown by: in a folder with no shelf.json, `python3 -m shelf export` prints an empty output; expected `id,title,author,status,added`.

Finding finding-1-2: blocking
Where: shelf/__main__.py, the export branch of main.
What: the command joins the fields with "," and does not quote them, so a title with a comma splits into two columns. AC2 requires that such a title reads back unchanged.
Shown by: after `python3 -m shelf add "War, and Peace" "Leo Tolstoy"`, `python3 -m shelf export` prints `1,War, and Peace,Leo Tolstoy,unread,<date>`, six fields in place of five.

Finding finding-1-3: improvement
Where: shelf/export.py, COLUMNS.
What: the column list repeats the field names of store.add; a later field added to store.add will not reach the export.
Shown by: reading store.add and export.COLUMNS side by side.
