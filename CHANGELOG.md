# Changelog

## 1.3.0

Changed:

- An agent starts a run itself for any change it is given, from the smallest to the biggest. The request does not need to name Crisol. Before, an agent started a run only when a person asked for one.
- The entry file and the manifesto state that the request does not approve the specification. The agent stops at the specification page until the owner approves it. The owner can still state the approval with the request, and the run is then a small fix. The merge stays with the owner, as before.

The CLI and the review agents did not change.

To update, follow "Update and removal" in [`INSTALL.md`](INSTALL.md). Replace every copy of the skills. After the update, a request for a change is enough to start a run.

Tested:

- One interactive session in Claude Code 2.1.358 on macOS, with a request that did not name Crisol. The agent started a run, wrote the specification page, and asked for the approval. The session ended there. It does not cover the later stages, or a session in which nobody is present to approve. See [What was tested](docs/what-was-tested.md#version-130) for the limits.
- The unit tests cover the CLI and the checks of this repository.

## 1.2.0

Changed:

- Current Kiro versions need only the agent files in `.kiro/agents/`. Kiro CLI from version 3.7.1 and the Kiro IDE 1.7.76 read the skills in `.agents/skills/`. With a second copy in `.kiro/skills/`, the IDE lists each skill two times.
- `INSTALL.md` keeps the copy in `.kiro/skills/` only for older Kiro versions. An installation with both copies still works, and `crisol start` still checks both.
- `INSTALL.md` checks the Kiro agent files with `kiro-cli agent validate --path <file>`.
- `README.md`, `INSTALL.md`, and the manifesto state that the shell of a review agent can write files. The rules of the agent forbid a change to a tracked file, and the list of tools does not block one.

Tested:

- Runs in Kiro CLI 3.14.0 and in the Kiro IDE 1.7.76, up to the push of one commit. They used version 1.1.0. The skills and the review agents of 1.2.0 differ from it only in the version number. See [What was tested](docs/what-was-tested.md#version-120) for the results, the two cases in which the agent left the method, and the limits.

To update an installation with a copy in `.kiro/skills/`, delete that copy or replace it together with the others. Kiro CLI from version 3.7.1 uses the copy in `.kiro/skills/` when both exist, so an old copy there hides the new version. Follow "Update and removal" in [`INSTALL.md`](INSTALL.md).

## 1.1.0

Changed:

- An agent can start a run when a person asks for one. It never starts a run on its own initiative. Before, one agent product let only a person start the skill. The approval of the specification and the merge stay with the owner, as before.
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
