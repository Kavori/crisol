# Changelog

## 1.1.0

Changed:

- An agent can start a run when a person asks for one. It never starts a run on its own initiative. Before, one agent product let only a person start the skill. The approval of the specification and the merge stay with the owner, as before.
- `crisol start` warns when a skill folder, a skill file, an agent file, or `CLAUDE.md` is a symbolic link. It names the links and records them. The run continues, and the exit code stays 0. Version 1.0.0 said nothing about a link.
- `INSTALL.md` asks for real copies in `.claude/skills/` and `.kiro/skills/`, and no symbolic links. Its commands remove an old link before they copy.
- `INSTALL.md` explains why `CLAUDE.md` keeps the line `@AGENTS.md`, also after a removal of the method. It also says which copy Kiro CLI uses when two have the same name.

Fixed:

- The command for `CLAUDE.md` wrote an empty first line into a new file.
- The same command wrote into `AGENTS.md` when `CLAUDE.md` was a symbolic link to it.

To update from 1.0.0, follow "Update and removal" in [`INSTALL.md`](INSTALL.md). Replace every copy of the skills.

The unit tests cover the CLI and the checks of this repository. No new agent session tests were run for 1.1.0. See [What was tested](docs/what-was-tested.md#version-110).

## 1.0.0

The first public release. It contains:

- The skill `crisol`: the entry file, the reference files, four example specification pages, and the `crisol` CLI.
- The skill `crisol-writing`: the writing rules for the texts of a run.
- Two review agents, the analyzer and the reviewer, with example files for Claude Code, Grok, Kiro, and Antigravity.
- The manifesto, which is the full text of the method.

[What was tested](docs/what-was-tested.md) lists the tests and their limits.
