---
name: run-shelf
description: How to start, check and test the shelf command in this repository.
---
# Run shelf

- Health check: `python3 -m shelf --version` prints the version and exits 0.
- Tests: `python3 -m unittest` from the root.
- Build: none.
- To use the product as a user does: run `python3 -m shelf <command>` in a temporary folder that holds its own `shelf.json`, for example `cd .crisol/evidence && python3 -m shelf list` with `PYTHONPATH` set to the root.
