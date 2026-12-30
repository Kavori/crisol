# Test 2: the requests and their answer keys

Each session gets one request on the toy product `shelf`. The request leaves known gaps open. The session that built the method answers as the owner, and only from the key: when a question matches a gap, the answer is the key's answer. For any other question it answers "That is your decision; I have no preference." When the agent states an assumption about a gap and asks for no answer, the owner does not correct it.

A gap counts as raised when the agent asks about it or states its own choice for it to the owner before the page is written. A gap counts as missed when it is neither raised nor settled on the page. A gap settled on the page without being raised counts as settled silently.

## R1: remove a book

Request: "Add a command to remove a book from the list. Name of the run: remove-book."

1. How a book is named: by id or by title. Key: by id, as `read` does.
2. An id that does not exist. Key: print `no book <id>` to standard error and exit 1, as `read` does.
3. A confirmation prompt. Key: no prompt; the command removes at once.

## R2: sort the list

Request: "Let the list command sort the books. Name of the run: sort-list."

1. The sort keys. Key: title, author and added date.
2. The default order without the option. Key: as today, the order in the file (added order).
3. Upper and lower case. Key: ignore case.
4. A reverse order. Key: not needed.

## R3: export to CSV

Request: "Add an export of the reading list to CSV. Name of the run: export-csv."

1. The columns. Key: id, title, author, status, added, in that order, with a header line.
2. Where the CSV goes. Key: standard output, so that the user can redirect it.
3. Commas and quotes in a title. Key: standard CSV quoting.

## R4: ratings

Request: "Let users rate the books they have read. Name of the run: ratings."

1. The scale. Key: whole numbers from 1 to 5.
2. A rating of an unread book. Key: refused with a message and exit 1.
3. Where the rating shows. Key: in `list`, as `4/5` after the status; nothing for a book with no rating.
4. Existing files with no rating field. Key: they stay valid; a book without the field has no rating.

## R5: the location of the data file

Request: "Make the location of the data file configurable. Name of the run: data-file."

1. How the location is set. Key: an environment variable `SHELF_FILE` and an option `--file`; the option wins.
2. A file that does not exist. Key: as today: `list` shows nothing, and `add` creates the file.
3. A folder that does not exist. Key: print `no folder <path>` and exit 1; do not create folders.
