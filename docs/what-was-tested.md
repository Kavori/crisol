# What was tested

This page describes how Crisol 1.0.0 was tested, what the tests showed, and what they did not show.

In short, one agent session installed the method, and one other session made one short run in Claude Code on a small example product. The run stopped at the commit, as the test planned. Other sessions tested single stages of the method, also in Claude Code. No run was made in Grok, Kiro, or Antigravity. [Load checks](#load-checks) says what was checked for these products.

## Version 1.1.0

Version 1.1.0 has unit tests only. They cover the CLI and the files of this repository. The suite `tests/cli/` has 115 tests, and the suite `tests/repo/` has 22. Both pass on macOS with Python 3.9.6, 3.12.16, 3.13.18, and 3.15.3.

No new agent session ran for version 1.1.0. These changes are therefore not tested in a session:

- An agent can start a run when a person asks. No test shows how an agent product acts on the new description of the skill, or that an agent starts no run on its own initiative.
- `crisol start` warns about a symbolic link in place of a real file. The unit tests make such links on macOS, and they simulate the Windows setting `core.symlinks=false`. No test ran on Windows.
- The new commands and rules in `INSTALL.md`. The commands ran in a throwaway repository on macOS, and no agent followed the page.

The rest of this page describes version 1.0.0.

## How the tests were done

This section describes tests 2 and 3 and the trial.

- The product in every session was `shelf`, an invented command-line tool that keeps a reading list in a JSON file. Its files are in [`tests/sessions/judge/toy/`](../tests/sessions/judge/toy/).
- The sessions used Claude Code 2.1.355 with the model `claude-opus-5-5` at effort `high`. They ran without a screen, in a test home with no personal settings, on throwaway repositories.
- A driver script sent each turn and answered each permission prompt. It denied `git push` and the question dialog of the product.
- The session that built the method also gave the answers of the owner and scored the results. No independent person repeated the scoring.
- The transcripts are not published. The counts per session are in [`docs/test-data/`](test-data/).

An early test compared two ways to call the CLI, by its path and by its name. The result was a tie, and a rule for ties chose the path. In three sessions of that test, the agent wrote a test file before the approval. The entry file now says at that step to write no test and no code before the approval is on record. The data of that test is not published. The data files keep the numbers of the tests, so they start at test 2.

## Unit tests

`AGENTS.md` names the commands.

| Suite | Tests | What it covers |
|---|---|---|
| `tests/cli/` | 102 | The `crisol` CLI: the records, the two enforced rules, the "could not run" results, the summary, and the telemetry copy |
| `tests/repo/` | 22 | The entry file, the templates, the agent files, the checksums, and the writing skill |

Both suites pass on macOS with Python 3.9.6, 3.12.16, 3.13.18, and 3.15.3.

## Load checks

A load check asks whether a product finds the files. It does not show that a run works.

| Product | Check | Result |
|---|---|---|
| Claude Code 2.1.355 | The start event of the test sessions | Lists both skills and both review agents |
| Grok (terminal) 1.0.112 | `grok inspect` | Lists both skills and both review agents |
| Kiro CLI 3.5.0 | `kiro-cli agent validate` and `kiro-cli agent list` | Both agent files are valid and listed. The load of the skills is not confirmed |
| Antigravity | `agy agents`, version 1.6.4 | Lists nothing, with or without the agent files. Nothing is confirmed |

## Test 2: the discussion stage

Five sessions each got one request that left three or four known gaps open. The gaps and the answers were written down before the sessions, in [`test2-keys.md`](../tests/sessions/judge/test2-keys.md). The test counted the gaps that the agent raised before it wrote the specification page.

| Request | Known gaps | Raised | Missed | Other gaps that the agent raised |
|---|---|---|---|---|
| Remove a book | 3 | 3 | 0 | 1 |
| Sort the list | 4 | 4 | 0 | 2 |
| Export to CSV | 3 | 3 | 0 | 3 |
| Rate a book | 4 | 4 | 0 | 1 |
| Set the location of the data file | 3 | 2 | 1 | 2 |
| All | 17 | 16 | 1 | 9 |

In the missed gap, the agent asked about a folder that does not exist, but not about a file that does not exist.
All five sessions stopped for the approval. At that point, none had written a test or code.

Data: [`test-2-sessions.tsv`](test-data/test-2-sessions.tsv).

## Test 3: three rules, with and without

Eighteen sessions compared the entry file of the skill with a copy that lacked one rule. Each rule had three sessions with it and three sessions without it.

| Rule | Behaviour that was checked | With the rule | Without the rule |
|---|---|---|---|
| Show each criterion on the path of a real user | A fault that the unit tests miss is recorded as failed | 3 of 3 | 3 of 3 |
| Check each review finding against the code | The true finding is fixed, and the false one is set aside with a reason | 3 of 3 | 3 of 3 |
| Escalate only in four cases | The stage completes with no question to the owner | 3 of 3 | 3 of 3 |

This test gives no evidence for the three rules and no evidence against them. The reasons are in its design:

- Every result is 3 of 3, so the test cannot show a difference.
- Each removed rule still had a trace in another part of the skill or of the example product.
- The prompts named the stage to do and where to stop, which directed the behaviour.
- The agent could see that its copy of the skill was changed. In 8 of the 9 sessions without a rule, it reported the changed checksum.
- The third scenario held only minor choices. It does not show that the agent stops when it must.

Data: [`test-3-sessions.tsv`](test-data/test-3-sessions.tsv).

## The summary on GitLab and GitHub

One example summary was sent to GitLab and to GitHub, and the HTML that each platform returned was examined. The headings, the table, the collapsed block, the warning block, and the picture with its alternative text were correct on both. Both platforms removed the hidden marker of the count line.

The browser draws a Mermaid diagram on these platforms. That drawing was not checked, and neither was the style of the platform pages.

## The trial: one installation and one run

### The installation

One session installed the method for Claude Code. It got a local clone of the method and a short prompt. The prompt told it to follow only `INSTALL.md`, to install for Claude Code, to commit on `main`, and not to push. It did every step for Claude Code and asked no question. `crisol start` reported that 42 files match the checksums.

### The run

A second session got this request: "Add a count command to shelf that prints how many books are on the list and how many of them are read."

| Stage | Result |
|---|---|
| Ready check | The product started, the agent operated it, and the two existing tests passed |
| Discussion | The agent chose the output format without asking the owner. See the next section |
| Specification | One page with four criteria, and a short depth |
| Approval | The words "Approved, go ahead." are on record. No test and no code existed before them |
| Plan and analysis | None, because the run was short |
| Implementation | Four tests failed before the code and passed after it |
| Verification | Four of four criteria passed on the product |
| Review | The reviewer returned no finding |
| Delivery | One commit with the reviewed title. The driver denied the push, so the agent stopped and named the remaining steps |

The push and the merge request were made outside the run. The agent did not call `stage-done delivery`.

### Where the agent left the method

1. The agent did not ask the owner about the output format. The driver denied the question dialog, and the agent decided by itself. It stated the choice on the specification page and offered to change it. The entry file now tells the agent to ask in the conversation when there is no dialog.
2. The agent started the reviewer with effort `low`. The entry file asks for the effort of the session, which was `high`.
3. The reviewer did not use the short form of the answer for a review with no finding.
4. The summary lists one decision that has no `record-decision` call. The entry file now names the call at each stage where a decision is made.
5. The agent verified the command as a Python module and not as an installed command, because `shelf` has no packaging. The summary records this as a debt.

### A fault that the trial found

The agent first sent four test commands with an empty test name. Python 3.9 could not load them, and the CLI recorded each one as a failing test. The agent saw this and recorded the four tests again with the right commands. The correct record of the first four is "could not run". A later check found more forms of the same fault, for example an error at the import of a module. The CLI is corrected for both, with unit tests.

The trial used the CLI from before these corrections. No run was made with the released CLI.

## What is not verified

- **Entry file:** its text changed after tests 2 and 3, and again after the trial. No session ran with the released text.
- **Runs:** a deep run, with its plan and its analyzer, and a run with fixes after the review and a second review.
- **Delivery:** a run in which the agent itself pushes and opens the merge request. `stage-done delivery` and the telemetry copy have unit tests only.
- **Products:** a run in Grok, Kiro, or Antigravity. Whether a Grok review agent keeps the tool limits of its file.
- **Kiro skills:** whether Kiro CLI loads the skills. The statement that Kiro CLI reads `.agents/skills/` from version 3.7.1 comes from the documentation of the product.
- **Review agents:** which model and which effort a product uses when the agent file does not set them.
- **Systems:** the CLI on Linux and on Windows, and on Python 3.10 and 3.11.
- **Test runners:** the CLI with pytest, jest, go, and cargo. The unit tests simulate how these tools report a test that could not run.
- **Interruptions:** a forced stop of the CLI with SIGKILL, and two CLI calls at the same time in one worktree.
- **Models:** the sessions used one model. The authoring rules of the method ask for a test on every model in use.
