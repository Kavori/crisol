# Install Crisol 1.0.0

You install Crisol by copying files into your repository. The files are plain text, and each repository gets its own copy.

## The files

This table lists the required files.

| Copy this | To this place in your repository | What it is for |
|---|---|---|
| `skills/crisol/` | `.agents/skills/`. For Claude Code, also `.claude/skills/` | The method skill, with the `crisol` CLI |
| `skills/crisol-writing/` | The same folders as `skills/crisol/` | The writing rules for the texts of a run |
| `agents/source/`, two files | The agent folder of your agent product, with the header that the product reads | The two review agents: the analyzer and the reviewer |

The folders `agents/claude-code/`, `agents/grok/`, `agents/kiro/`, and `agents/antigravity/` are examples. Each folder holds the same two agents, with a header that the build wrote for one product. What was tested differs per product: see [What was tested](docs/what-was-tested.md#load-checks).

## What you need

- Git, and Python 3.9 or later on the machine of the run. The `crisol` CLI uses only the standard library.
- An agent product that loads skills and starts review agents from files.
- The file `AGENTS.md` at the root of your repository, under 200 lines. It holds the rules that every agent reads (item 1 of the [repository checklist](skills/crisol/references/repository-checklist.md)). The method skill relies on it, because no other agent relays those rules to the author of a run. If the repository has no `AGENTS.md`, write it before the installation.
- A network connection for the clone.

Run every command at the root of the main checkout of your repository, not in a git worktree. In a worktree, `.git` is a file, and the command for `.git/info/exclude` fails.

Clone version 1.0.0 next to your repository. `$METHOD` is the path of that clone in the steps:

```sh
git clone --branch v1.0.0 https://github.com/Kavori/crisol ../crisol
METHOD=../crisol
```

## 1. Copy the method skill and the writing skill

Every installation gets the two skills in `.agents/skills/`:

```sh
mkdir -p .agents/skills
cp -R "$METHOD/skills/crisol" "$METHOD/skills/crisol-writing" .agents/skills/
```

The CLI is then at `.agents/skills/crisol/scripts/crisol`. The entry file and the review agents call it by that path, from the root of the repository. Do not move it.

## 2. Add the two ignore rules

The working files of a run are in `.crisol/` at the root of its worktree. They stay out of git:

```sh
printf '\n.crisol/\n' >> .gitignore
printf '\n.crisol/\n' >> .git/info/exclude
```

The rule in `.git/info/exclude` protects a branch whose `.gitignore` is older than the installation.

## 3. Install the two review agents

Copy an example, or write the header yourself. To write it, copy the two files of `agents/source/`, and add the fields that your product reads. Kiro needs a JSON file, so start from its example. Give each agent read tools and a shell, and no edit tool.

`crisol start` compares the agent files in `.claude/agents/`, `.grok/agents/`, `.kiro/agents/`, and `.agents/agents/` with the examples. If you wrote the header by hand, it reports "differs" for that file, and the run continues.

These commands copy the examples. Run only the blocks of the products that you use. The block for Claude Code also makes the second copy of the skills, and it adds the line that makes Claude Code read `AGENTS.md`:

```sh
# Claude Code
mkdir -p .claude/skills .claude/agents
cp -R "$METHOD/skills/crisol" "$METHOD/skills/crisol-writing" .claude/skills/
cp "$METHOD"/agents/claude-code/*.md .claude/agents/
grep -qx '@AGENTS.md' CLAUDE.md 2>/dev/null || printf '\n@AGENTS.md\n' >> CLAUDE.md

# Grok, only if you do not use Claude Code
mkdir -p .grok/agents
cp "$METHOD"/agents/grok/*.md .grok/agents/

# Kiro
mkdir -p .kiro/agents
cp "$METHOD"/agents/kiro/*.json .kiro/agents/

# Kiro CLI before 3.7.1, or the Kiro IDE: also copy the skills
mkdir -p .kiro/skills
cp -R "$METHOD/skills/crisol" "$METHOD/skills/crisol-writing" .kiro/skills/

# Antigravity
mkdir -p .agents/agents
cp "$METHOD"/agents/antigravity/*.md .agents/agents/
```

If you use Claude Code and Grok, do not copy the example for Grok, because Grok also reads `.claude/agents/`.

This table shows what each of the four products reads, and the version that the build tested. It is not a promise of support. The statement on Kiro skill folders comes from the documentation of Kiro and was not tested:

| Product | Verified with | Where it reads the skills | Instruction file |
|---|---|---|---|
| Claude Code | 2.1.355 | `.claude/skills/` | `CLAUDE.md` with the line `@AGENTS.md` |
| Grok (terminal) | 1.0.112 | `.agents/skills/` | `AGENTS.md` |
| Kiro CLI | 3.5.0, for the agents only | `.agents/skills/` from version 3.7.1. Before 3.7.1, and in the Kiro IDE, `.kiro/skills/` | `AGENTS.md` |
| Antigravity | not confirmed | `.agents/skills/` | `AGENTS.md` |

### The rule for two copies under one name

Each agent product in use sees one skill named `crisol`, one named `crisol-writing`, and one agent file per agent name. Make a second copy only for a product that does not read the first folder. When a product still sees two copies with one name, the two hold the same bytes:

- Grok reads `.agents/skills/` and `.claude/skills/`. With both present, it lists the copy in `.agents/skills/`. Both copies are the same, so either is right.
- Grok reads agent files from `.grok/agents/` and from `.claude/agents/`, not from `.agents/agents/`. With Claude Code in use, Grok uses the Claude Code agent files, and the repository has no `.grok/agents/` copy of them. The Claude Code and Grok files have the same tools; the Claude Code file also has `model: inherit`.
- Never keep two different files with one name, for example an old copy next to a new one. Replace a folder whole when you update.

### What is not confirmed

- Antigravity: `agy agents` (1.6.4) lists nothing, with or without the agent files, so the load of the skills and of the agent files is not confirmed. Check in the app that the skill `crisol` and the agents `crisol-analyzer` and `crisol-reviewer` appear, and that the folder is trusted.
- Kiro: the skills could not be listed without a chat, so their load is not confirmed. That Kiro CLI reads `.agents/skills/` from version 3.7.1 comes from its documentation, not from a test. The agent files validate and list with Kiro CLI 3.5.0.
- Grok: that a review agent keeps the tool limits of its file was not tested in a chat. The load of both skills and both agents was checked with `grok inspect`.
- Model and effort of a review agent: no agent file sets the effort, and the Grok and Kiro files set no model. The Claude Code and Antigravity files set `model: inherit`, so the review agent uses the model of the session. What Grok and Kiro use without a model field, and what effort each product gives a review agent, is not verified. The entry file therefore tells the agent to start each review agent with the model and the effort of its session; where the product has no such setting, the review agent runs with the default of the product.
- No other product was tested, and the repository has no example for one.

## 4. Optional files of the repository

- `docs/crisol/settings.md`: `key: value` lines. Keys: `language` (for example `Spanish`), `summary-template` (the path of the repository's own template for the description of a merge request), and `additional-part` (repeatable: the name of the part, a colon, and what it holds). Without the file: English, no additional part, the Crisol summary template.
- `docs/crisol/colours.css`: one `:root` rule with the nine colour variables and one `@media (prefers-color-scheme: dark)` rule, in the form of the example pages. It replaces the colour block of the page template.
- `docs/standards/<topic>.md`: a standard of the repository that replaces the default standard of that topic.
- A run skill named `run-<name>`, in the skill folder of each product in use. The repository checklist of the method says what it holds.

## 5. Check the installation

1. Commit the files to the default branch, because the branch of a run starts there.
2. Start a check in a new worktree:

	```sh
	git worktree add ../install-check -b install-check
	(cd ../install-check && python3 .agents/skills/crisol/scripts/crisol start install-check)
	```

	It prints how many files match the checksums. A line "checksum mismatches recorded" names a file that differs from the version. Copy that file again, unless it is an agent file whose header you wrote by hand.
3. Remove that worktree and its branch:

	```sh
	git worktree remove ../install-check
	git branch -d install-check
	```

	The check leaves nothing in the repository, because `.crisol/` is ignored.
4. Start a run in your agent product with the skill `crisol` and a request, for example `/crisol <request>` in Claude Code. The skill starts only when a person starts it.

## Update and removal

- Update: delete the copied folders and files of the method, then copy the new version in the same way. Delete the old files first. `crisol start` does not report an extra file that an older version left behind.
- Removal: delete the copied folders and files of steps 1 and 3, the `@AGENTS.md` line if the method added it, and the two ignore rules. The summaries in `docs/changes/` stay; they are part of the history of the repository.
