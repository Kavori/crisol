# Crisol: rules for agents

## This repository is public

Everything here is public: files, commit messages, branch names and pull requests. Do not write the name of a client, a company or a person, a private host name or address, a path of a personal machine, or a working note for the owner. Use invented names, for example Acme. When you are not sure, ask before you push.

## Layout

- `skills/crisol/`: the method skill that a repository copies. `SKILL.md` is the entry file, `scripts/crisol` the CLI, `references/` the files the entry file names, `CHECKSUMS` the SHA-256 of every file of the version.
- `skills/crisol-writing/`: the writing skill, a copy of pstack with the edits in `SOURCE.md`.
- `agents/source/`: the two review agents, a required part of the method. `agents/<product>/` holds examples: the same two agents with the header that one product reads. They are generated, so do not edit them, and do not move them, because the CLI reads their paths from `CHECKSUMS`.
- `tools/build-agents.py` writes `agents/<product>/`; `tools/build-checksums.py` writes `skills/crisol/CHECKSUMS`. Run both after every change under `skills/` or `agents/source/`.
- `docs/manifesto/crisol-1.3.0.md`: the text of the method. `docs/run-lifecycle.svg`: the picture of a run, which the README and the manifesto show. `docs/examples/`: an example page that the manifesto links.
- `docs/what-was-tested.md`: the tests of version 1.0.0, their results and their limits, and what was tested for 1.1.0, 1.2.0 and 1.3.0. `docs/test-data/`: the counts per test session that the page cites. The data files are records, so do not change them.
- `docs/images/spec-with-screen.png`: the picture in the README, made from `skills/crisol/assets/examples/spec-with-screen.html`. Make it again when that page changes.
- `tests/cli/`, `tests/repo/`: unit tests. `tests/repo/compare_sources.py` compares the writing skill with a clone of pstack, and it is not a part of the unit tests. `tests/sessions/`: the scripts that test the entry file in agent sessions. Their needs and limits are in `tests/sessions/judge/README.md`.
- `LICENSE`: the MIT licence of this repository. `skills/crisol-writing/` has its own notice.
- `INSTALL.md`: how a repository installs the method, by a copy of files. It is the only place with the full procedure.
- `CLAUDE.md`: one line that makes Claude Code read this file.
- `CHANGELOG.md`: what each version contains. `SECURITY.md`: how to report a vulnerability.

## Tests

- `python3 -m unittest discover -s tests/cli` and `python3 -m unittest discover -s tests/repo`, on Python 3.9 or later.
- `python3 tools/build-agents.py --check` and `python3 tools/build-checksums.py --check`.
