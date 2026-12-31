# What was tested

This page describes how Crisol was tested, what the tests showed, and what they did not show.

In short:

- Version 1.0.0: one agent session installed the method, and one other session made one short run in Claude Code on a small example product. The run stopped at the commit, as the test planned. Other sessions tested single stages of the method, also in Claude Code.
- Version 1.1.0: two runs in Kiro CLI and one run in the Kiro IDE went up to the push of one commit, on the same example product. [Version 1.2.0](#version-120) describes them.
- Version 1.3.0: in one interactive session in Claude Code, the agent started a run itself and stopped at the specification page to ask for the approval. The session ended there. See [Version 1.3.0](#version-130).
- No complete run was made in Grok or Antigravity. [Load checks](#load-checks) says what was checked for these products.
- No run opened a merge request.

## Version 1.3.0

Version 1.3.0 changes when a run starts: an agent starts a run itself for any change it is given, even when the request does not name Crisol. It also says that a request without words of approval is not an approval. The CLI is the same file as in version 1.2.0. The review agents are the same files too.

### The session

One session tested the new rule on 2026-12-31. It was an interactive session of Claude Code 2.1.358 on macOS, with an Opus model at effort `high` and the permission mode `auto`. The repository was a throwaway repository with Crisol 1.3.0 installed. Its `AGENTS.md` did not mention Crisol.

The request was: "Add a count command that prints how many books are on the list." It did not name Crisol.

| Point | Result |
|---|---|
| Start | The agent said that it would start a Crisol run, and it loaded the skill `crisol` |
| Worktree | The agent created a worktree for the run |
| Ready check | Passed |
| Specification | The agent wrote the specification page |
| Approval | The agent asked the owner to approve the page. It said that it had not written code or tests |

The records of the run show the stages `ready-check`, `discussion`, and `specification`. They show no approval, and the run changed no code. The session was then stopped without an approval.

### Limits of the session

- It was one session, with one product and one small change, on macOS only. No other agent product was tested with the new rule.
- It does not show what an agent does when nobody is present to approve. In an earlier test of that case, [the agent recorded the request as the approval](#where-the-agent-left-the-method-in-kiro).
- It does not cover the stages after the specification page, a push, or a merge request.

The sessions in [Version 1.2.0](#version-120) used the earlier rule, under which a run started only when a person asked. They do not show how an agent follows the new rule.

### Unit tests of version 1.3.0

The suite `tests/cli/` has 104 tests, and the suite `tests/repo/` has 23. Both pass on macOS with Python 3.9.6, 3.12.16, 3.13.18, and 3.15.3.

## Version 1.2.0

Version 1.2.0 changes the installation for Kiro and the statements on Kiro. Its skills and review agents differ from version 1.1.0 only in the version number, and the CLI is the same file. No agent session ran with version 1.2.0 itself.

At its release, the suite `tests/cli/` had 104 tests, and the suite `tests/repo/` had 22. Both passed on macOS with Python 3.9.6, 3.12.16, 3.13.18, and 3.15.3.

### How the Kiro tests were done

The tests ran on 2026-12-30 with the files of version 1.1.0. They used Kiro CLI 3.14.0 and the Kiro IDE 1.7.76 on macOS, with the model Claude Opus 5.5 at effort `high`. Each repository was a throwaway copy of the example product `shelf`. In the runs that pushed, the remote was a local repository, and the request or the approval told the agent to push and to open no merge request. The Kiro CLI sessions ran in non-interactive mode, and the Kiro IDE sessions were interactive. The transcripts are not published.

### Load of the files

| Check | Result |
|---|---|
| `kiro-cli agent validate --path <file>` | Both agent files are valid. Version 3.14.0 requires `--path` |
| `kiro-cli agent list` | Lists both review agents from `.kiro/agents/` |
| Kiro CLI, skills only in `.agents/skills/` | Loads both skills |
| Kiro CLI, skills in `.agents/skills/` and `.kiro/skills/` | Loads one copy. A mark in the copy of `.kiro/skills/` showed that this copy wins |
| Kiro IDE, skills only in `.agents/skills/` | The panel "Agent Steering & Skills" lists each skill one time |
| Kiro IDE, skills in both folders | The same panel lists each skill two times |

### Runs

| Product | Where the skills were | Depth | How far it went |
|---|---|---|---|
| Kiro CLI | `.agents/skills/` | Short | One pushed commit |
| Kiro CLI | Both folders | Deep | One pushed commit |
| Kiro IDE | Both folders | Short | One pushed commit |
| Kiro IDE | `.agents/skills/` | Short | The specification. The test ended there |
| Kiro IDE | `.agents/skills/` | Deep | The plan, the analyzer, and the first failing test. The test ended there |

What the runs showed:

- **Start:** the agent started a run when the request asked for one. A request that did not ask for a run started none, in Kiro CLI and in the Kiro IDE.
- **Approval:** in the short run of each product, the agent stopped at the specification. It did not accept an answer that was not an approval, for example "I have not decided yet". It then recorded the words of the approval. In the Kiro IDE, which was interactive, the agent stopped by itself: the request did not tell it to stop. In Kiro CLI, the request had told the agent to stop there.
- **Tests first:** in the three runs with a commit, each new test failed before the code and passed after it. In the two short runs, the review led to a corrected test, and that test failed against a deliberate fault.
- **Review:** the review agents ran as sub-agents with a fresh context. The reviewer examined the change and then the fixes. The analyzer ran in the two deep runs.
- **Model:** the review agents in Kiro CLI used the model of the session. The transcripts do not show their effort.

### Where the agent left the method in Kiro

1. The deep run in Kiro CLI was non-interactive: nobody was present to answer. The request did not tell the agent to stop. The agent recorded the request as the approval and continued. It said so in its report and in the summary. The entry file asks for an approval in the conversation, and the CLI cannot detect this case. The interactive run in the Kiro IDE also had no instruction to stop, and it stopped by itself at the specification page.
2. In the Kiro IDE, the agent called `stage-done delivery` after the push, although no merge request existed. The two runs in Kiro CLI did not call it.

### Limits of the Kiro tests

- An interactive session of Kiro CLI was not tested separately. Version 1.2.0 changes nothing for non-interactive mode, where the owner cannot answer.
- A review agent in Kiro has no edit tool, but its shell can write files. Asked to edit a tracked file, the reviewer refused and named its rule. This limit is therefore a rule of the agent and not a block of the product.
- In the Kiro IDE, the setting "Approve for me" gave an error at the start of the reviewer. A manual "Allow" was necessary.
- Which copy a chat in the Kiro IDE uses when a skill is in both folders was not determined.
- Kiro on Windows and on Linux, and versions of Kiro other than these two, were not tested.

## Version 1.1.0

At its release, version 1.1.0 had unit tests only. They covered the CLI and the files of this repository. The suite `tests/cli/` had 104 tests, and the suite `tests/repo/` had 22. Both passed on macOS with Python 3.9.6, 3.12.16, 3.13.18, and 3.15.3.

No agent session ran before the release of version 1.1.0. These changes were therefore not tested in a session at that time:

- An agent can start a run when a person asks. The later tests in Kiro cover this change, and [Version 1.2.0](#version-120) describes them. No test covers it in another product.
- The new commands and rules in `INSTALL.md`. The commands ran in a throwaway repository on macOS, and no agent followed the page. No test ran on Windows.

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

A load check asks whether a product finds the files. It does not show that a run works. These checks are from version 1.0.0. The later checks of Kiro are in [Version 1.2.0](#load-of-the-files).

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

The trial used the CLI from before these corrections. The later runs in Kiro used the corrected CLI.

## What is not verified

- **Entry file:** its text changed after tests 2 and 3, after the trial, and again in version 1.3.0. One session in Claude Code ran with the text of version 1.3.0, up to the request for the approval. Only the sessions in Kiro ran with the released text of version 1.1.0.
- **Approval:** with version 1.3.0, what an agent does when nobody is present to approve.
- **Runs:** with version 1.3.0, every stage after the specification page. In Claude Code, a deep run, and a run with fixes after the review and a second review.
- **Delivery:** a run in which the agent opens the merge request. The telemetry copy has unit tests only.
- **Products:** a complete run in Grok, and any run in Antigravity. The desktop app of Grok Build. Whether a Grok review agent keeps the tool limits of its file.
- **Kiro:** the points in [Limits of the Kiro tests](#limits-of-the-kiro-tests). The statement that Kiro CLI reads `.agents/skills/` from version 3.7.1 comes from the documentation of the product, and only version 3.14.0 was tested.
- **Review agents:** which effort a product uses when the agent file does not set it. Which model Grok uses when the agent file does not set it.
- **Systems:** every agent product on Windows. The CLI on Linux and on Windows, and on Python 3.10 and 3.11.
- **Test runners:** the CLI with pytest, jest, go, and cargo. The unit tests simulate how these tools report a test that could not run.
- **Interruptions:** a forced stop of the CLI with SIGKILL, and two CLI calls at the same time in one worktree.
- **Models:** the sessions used only Opus models. The authoring rules of the method ask for a test on every model in use.
