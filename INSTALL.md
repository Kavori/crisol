# Install Crisol 1.3.0

You install Crisol by copying files into your repository. The files are plain text, and each repository gets its own copy.

## The files

This table lists the required files.

| Copy this | To this place in your repository | What it is for |
|---|---|---|
| `skills/crisol/` | `.agents/skills/`. For Claude Code, also `.claude/skills/`. For an older Kiro version that does not read `.agents/skills/`, also `.kiro/skills/` | The method skill, with the `crisol` CLI |
| `skills/crisol-writing/` | The same folders as `skills/crisol/` | The writing rules for the texts of a run |
| `agents/source/`, two files | The agent folder of your agent product, with the header that the product reads | The two review agents: the analyzer and the reviewer |

The folders `agents/claude-code/`, `agents/grok/`, `agents/kiro/`, and `agents/antigravity/` are examples. Each folder holds the same two agents, with a header that the build wrote for one product. What was tested differs per product: see [What was tested](docs/what-was-tested.md).

## What you need

- Git, and Python 3.9 or later on the machine of the run. The `crisol` CLI uses only the standard library.
- An agent product that loads skills and starts review agents from files.
- The file `AGENTS.md` at the root of your repository, under 200 lines. It is a real file and not a symbolic link. It holds the rules that every agent reads (item 1 of the [repository checklist](skills/crisol/references/repository-checklist.md)). The method skill relies on it, because no other agent relays those rules to the author of a run. If the repository has no `AGENTS.md`, write it before the installation.
- A network connection for the clone.

Run every command at the root of the main checkout of your repository, not in a git worktree. In a worktree, `.git` is a file, and the command for `.git/info/exclude` fails.

Clone version 1.3.0 next to your repository. `$METHOD` is the path of that clone in the steps:

```sh
git clone --branch v1.3.0 https://github.com/Kavori/crisol ../crisol
METHOD=../crisol
```

## 1. Copy the method skill and the writing skill

Every installation gets the two skills in `.agents/skills/`. Step 3 makes a second copy for a product that does not read that folder: in `.claude/skills/` for Claude Code, and in `.kiro/skills/` for an older Kiro version.

Each of these folders holds real files that you commit, and no symbolic links. Git on Windows often has the setting `core.symlinks=false`. It then checks out a link as a plain text file, and the agent product finds no skill there.

First remove the links that an earlier setup left. If a link stays, `cp -R` writes through it into the folder that it points to:

```sh
for folder in .agents/skills .claude/skills .kiro/skills; do
  for link in "$folder" "$folder/crisol" "$folder/crisol-writing"; do
    if [ -L "$link" ]; then rm "$link"; fi
  done
done
```

`rm` removes only the link and not the files behind it. If the whole folder was a link, also copy the other skills that the product needs into the new folder. In a clone where Git wrote the links as text files, this loop does not find them. Remove each one with `git rm`.

Then copy the skills:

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

Copy an example, or write the header yourself. To write it, copy the two files of `agents/source/`, and add the fields that your product reads. Kiro needs a JSON file, so start from its example. Give each agent read tools and a shell, and no edit tool. A shell can still write files. The rules of the agent forbid a change to a tracked file, and the list of tools does not block one.

`crisol start` compares the agent files in `.claude/agents/`, `.grok/agents/`, `.kiro/agents/`, and `.agents/agents/` with the examples. If you wrote the header by hand, it reports "differs" for that file, and the run continues.

First remove the links that an earlier setup left, because `cp` also writes through a link to a file:

```sh
for folder in .claude/agents .grok/agents .kiro/agents .agents/agents; do
  for link in "$folder" "$folder"/crisol-analyzer.md "$folder"/crisol-reviewer.md "$folder"/crisol-analyzer.json "$folder"/crisol-reviewer.json; do
    if [ -L "$link" ]; then rm "$link"; fi
  done
done
```

The two notes of step 1 also apply here: copy the other agent files if the whole folder was a link, and use `git rm` for a link that Git wrote as a text file.

These commands copy the examples. Run only the blocks of the products that you use. The block for Claude Code also makes the second copy of the skills, and it adds the line that makes Claude Code read `AGENTS.md`. It first replaces a `CLAUDE.md` that is a symbolic link, also one that Git wrote as a text file. A write through the link changes `AGENTS.md`:

```sh
# Claude Code
mkdir -p .claude/skills .claude/agents
cp -R "$METHOD/skills/crisol" "$METHOD/skills/crisol-writing" .claude/skills/
cp "$METHOD"/agents/claude-code/*.md .claude/agents/
if git ls-files -s CLAUDE.md | grep -q '^120000'; then
  git rm -q CLAUDE.md 2>/dev/null || git rm -q --cached CLAUDE.md
fi
if [ -L CLAUDE.md ]; then rm CLAUDE.md; fi
if [ ! -s CLAUDE.md ]; then
  printf '@AGENTS.md\n' > CLAUDE.md
elif ! grep -qx '@AGENTS.md' CLAUDE.md; then
  printf '\n@AGENTS.md\n' >> CLAUDE.md
fi

# Grok, only if you do not use Claude Code
mkdir -p .grok/agents
cp "$METHOD"/agents/grok/*.md .grok/agents/

# Kiro, the CLI and the IDE
mkdir -p .kiro/agents
cp "$METHOD"/agents/kiro/*.json .kiro/agents/

# Only for an older Kiro version that does not read .agents/skills/, for example Kiro CLI before 3.7.1
mkdir -p .kiro/skills
cp -R "$METHOD/skills/crisol" "$METHOD/skills/crisol-writing" .kiro/skills/

# Antigravity
mkdir -p .agents/agents
cp "$METHOD"/agents/antigravity/*.md .agents/agents/
```

If `CLAUDE.md` was a link to a file other than `AGENTS.md`, add a line with `@` and the path of that file.

If you use Claude Code and Grok, do not copy the example for Grok, because Grok also reads `.claude/agents/`.

A current Kiro version needs only the agent files. Kiro CLI from version 3.7.1 reads the skills in `.agents/skills/`, and so does the Kiro IDE 1.7.76. Do not add a copy in `.kiro/skills/` for them: with both copies, the IDE lists each skill two times. The documentation of Kiro does not state which IDE version was the first to read `.agents/skills/`. If the "Agent Steering & Skills" panel of your IDE does not list the skill `crisol`, update the IDE or run the block for older versions.

With Kiro CLI, check the two agent files. Each command ends with exit code 0 when the file is valid:

```sh
kiro-cli agent validate --path .kiro/agents/crisol-analyzer.json
kiro-cli agent validate --path .kiro/agents/crisol-reviewer.json
```

This table shows what each product reads, and the version that was tested. The tests of Claude Code 2.1.355 and Grok used version 1.0.0, the test of Claude Code 2.1.358 used version 1.3.0, and the tests of Kiro used version 1.1.0. It is not a promise of support:

| Product | Verified with | Where it reads the skills | Instruction file |
|---|---|---|---|
| Claude Code | 2.1.355, and 2.1.358 up to the specification page | `.claude/skills/` | `CLAUDE.md` with the line `@AGENTS.md` |
| Grok (terminal) | 1.0.112 | `.agents/skills/` | `AGENTS.md` |
| Kiro CLI | 3.14.0 | `.agents/skills/` from version 3.7.1, according to its documentation. Before 3.7.1, `.kiro/skills/` | `AGENTS.md` |
| Kiro IDE | 1.7.76 | `.agents/skills/`. Older versions, `.kiro/skills/` | `AGENTS.md` |
| Antigravity | not confirmed | `.agents/skills/` | `AGENTS.md` |

Keep `CLAUDE.md` with the line `@AGENTS.md`, also with Claude Code 2.1.277 or later. According to its documentation, these versions can read `AGENTS.md` directly, but a `CLAUDE.local.md`, or a `CLAUDE.md` in a parent directory, stops that. The line works in these cases too. Use the line and not a symbolic link, because of the Windows setting in step 1.

### The rule for two copies under one name

Each agent product in use sees one skill named `crisol`, one named `crisol-writing`, and one agent file per agent name. Make a second copy only for a product that does not read the first folder. When a product still sees two copies with one name, the two hold the same bytes:

- Grok reads `.agents/skills/` and `.claude/skills/`. With both present, it lists the copy in `.agents/skills/`. Both copies are the same, so either is right.
- Grok reads agent files from `.grok/agents/` and from `.claude/agents/`, not from `.agents/agents/`. With Claude Code in use, Grok uses the Claude Code agent files, and the repository has no `.grok/agents/` copy of them. The Claude Code and Grok files have the same tools; the Claude Code file also has `model: inherit`.
- Kiro CLI from version 3.7.1 reads `.kiro/skills/` and `.agents/skills/`. When both hold a skill with the same name, the copy in `.kiro/skills/` wins. This was tested with 3.14.0. An old copy there hides a new one, so an update must replace both copies or remove the copy in `.kiro/skills/`.
- The Kiro IDE 1.7.76 also reads both folders, and its panel lists both copies. Which copy a chat uses was not determined. An installation with two equal copies works.
- Never keep two different files with one name, for example an old copy next to a new one. Replace a folder whole when you update.

### What is not confirmed

- Antigravity: `agy agents` (1.6.4) lists nothing, with or without the agent files, so the load of the skills and of the agent files is not confirmed. Check in the app that the skill `crisol` and the agents `crisol-analyzer` and `crisol-reviewer` appear, and that the folder is trusted.
- Kiro: the tests used Kiro CLI 3.14.0 and the Kiro IDE 1.7.76 on macOS. That Kiro CLI reads `.agents/skills/` from version 3.7.1 comes from its documentation. The versions between 3.7.1 and 3.14.0 were not tested.
- Kiro CLI in non-interactive mode: nobody is present to approve the specification. In one test run, the agent recorded the request as the approval and continued. Start a run in a session where you can answer. An interactive session of Kiro CLI was not tested separately.
- Kiro IDE: with the setting "Approve for me", the start of the reviewer ended with an error. A manual "Allow" started it.
- Grok: that a review agent keeps the tool limits of its file was not tested in a chat. The load of both skills and both agents was checked with `grok inspect`.
- Model and effort of a review agent: no agent file sets the effort, and the Grok and Kiro files set no model. The Claude Code and Antigravity files set `model: inherit`, so the review agent uses the model of the session. In Kiro CLI 3.14.0, the review agents used the model of the session. What Grok uses without a model field, and what effort each product gives a review agent, is not verified. The entry file therefore tells the agent to start each review agent with the model and the effort of its session; where the product has no such setting, the review agent runs with the default of the product.
- Windows, and the desktop app of Grok Build, were not tested.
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

	The check covers each copy of the skills that exists in `.agents/skills/`, `.claude/skills/`, and `.kiro/skills/`, and the agent files. It does not look for symbolic links. The commands of steps 1 and 3 remove them.
3. Remove that worktree and its branch:

	```sh
	git worktree remove ../install-check
	git branch -d install-check
	```

	The check leaves nothing in the repository, because `.crisol/` is ignored.
4. Start a run in your agent product with the skill `crisol` and a request, for example `/crisol <request>` in Claude Code. You can also state the change in your own words. The agent starts a run itself for any change it is given, even when the request does not name Crisol. One interactive session in Claude Code on macOS tested this rule with one small change. No other product was tested with it. If no run starts, name Crisol in the request. The agent stops at the specification page until you approve it.

## Update and removal

- Update: delete the copied folders and files of the method, then copy the new version in the same way. Replace every copy of the skills: `.agents/skills/`, `.claude/skills/`, and `.kiro/skills/`. Delete the old files first. `crisol start` does not report an extra file that an older version left behind.
- Update of an installation with a copy in `.kiro/skills/`: a current Kiro version does not need that copy, so delete it. Never leave the old version there. Kiro CLI from version 3.7.1 uses that copy and not the new one in `.agents/skills/`. If you keep the copy for an older Kiro version, replace it together with the others. This command deletes only the two skills of the method:

	```sh
	rm -rf .kiro/skills/crisol .kiro/skills/crisol-writing
	```

- Removal: delete the copied folders and files of steps 1 and 3, and the two ignore rules. Keep the `@AGENTS.md` line in `CLAUDE.md` when the repository still uses `AGENTS.md`, for example when it was prepared with [Jardin](https://github.com/Kavori/jardin). Without that line, Claude Code can miss the rules in `AGENTS.md`. The summaries in `docs/changes/` stay; they are part of the history of the repository.
