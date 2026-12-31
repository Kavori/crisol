# Crisol

Crisol is a method for delivering one software change with a coding agent.
You state a request, answer the agent's questions, and approve a one-page specification.
The agent writes the tests and the code. It shows each acceptance criterion on the running product. A second agent reviews the change. The agent then opens a merge request.
On GitHub, the merge request is a pull request.

An acceptance criterion is one sentence about the change that is either true or false.
A run is one use of the method for one change. It ends with an open merge request, and the merge is your decision.

Crisol is a set of files that you copy into a repository: two skills and two review agents.
A skill is a folder of instructions that a coding agent loads. The skill `crisol` also holds a script, the `crisol` CLI, which keeps the records of a run.
A review agent starts with a fresh context and has no edit tool. It has a shell, which can write files, so its rules forbid a change to a tracked file. The analyzer examines a plan, and the reviewer examines the finished change.
Crisol adds no hook, no CI check, and no permission rule.

![The nine stages of a run, with the approval as the one planned stop](docs/run-lifecycle.svg)

This page describes version 1.3.0. Its unit tests pass. One interactive session in Claude Code tested its new rule, that an agent starts a run itself for any change it is given. The request did not name Crisol. The agent started a run and stopped at the specification page to ask for the approval. The session ended there, so it does not cover the later stages. Version 1.1.0 was tested with two runs in Kiro CLI and one in the Kiro IDE, up to the push of one commit. Version 1.0.0 was tested with one short run in Claude Code, up to the commit. Each run was one small change in a throwaway repository, and none opened a merge request. See [What was tested](#what-was-tested).

The [manifesto](docs/manifesto/crisol-1.3.0.md) is the full text of the method.

## Who Crisol is for

Crisol is for people who direct a coding agent in a git repository on GitLab or GitHub. Use it to approve what the agent builds before it writes code.
Every change goes through Crisol, from the smallest to the biggest. For a fix of two lines, each part of the specification is one or two lines long.

At the start of a run, the agent checks two conditions:

- The product starts in the local environment, and the agent can operate it. A process that responds is not enough.
- The tests can run. A failing test does not stop the run.

Before the specification, the agent also checks the tools that the verification of the change needs, for example a browser or a simulator.
If one of these checks fails, the agent stops and tells you what is missing. You can override the check.

A run works better when the repository also has a run skill. This skill is named `run-<name>`, and it says how to start, test, and operate the product.
The [repository checklist](skills/crisol/references/repository-checklist.md) lists all ten items that make a run effective.

Crisol does not prepare a repository. [Jardin](https://github.com/Kavori/jardin) is a separate set of skills for that work.

## Install version 1.3.0

You install Crisol by copying files into your repository: the two skills and the two review agents. There is no package and no installer.

You need git, Python 3.9 or later, and an agent product that loads skills and starts review agents from files.
Your repository needs the file `AGENTS.md` at its root, with the rules that every agent reads.

Follow [`INSTALL.md`](INSTALL.md). It has the full procedure, with the commands for each product, the check of the installation, the optional settings, the update, and the removal.

## Start a first run

Choose a small change for the first run. The commands below are for Claude Code. Runs were also tested in Kiro CLI and in the Kiro IDE. There, give the request in your own words. See [What was tested](#what-was-tested).

1. Open Claude Code at the root of the repository.

	```sh
	claude
	```

2. Start the skill with your request.

	```text
	/crisol Add a count command that prints how many books are on the list
	```

	You can also state the change in your own words, for example "Add a count command". The agent starts a run itself for any change it is given, even when the request does not name Crisol. The request does not approve the specification. The agent stops at the specification page until you approve it.

	The agent creates a git worktree for the run. If your session is already in a worktree for this change, the agent uses that one.

3. Answer the agent's questions about the product.
4. Open the specification page from the link that the agent gives you.
5. If the page is wrong, say what to change. If it is right, approve it in the conversation. For example, write "Approved, go ahead."
6. If the agent asks for a decision after the approval, answer it. The run [waits for your answer](docs/manifesto/crisol-1.3.0.md#escalation).
7. Review the merge request that the agent opens.

To see the current stage of a run, use this command at the root of its worktree, not in your main checkout:

```sh
.agents/skills/crisol/scripts/crisol status
```

You can also approve in the request itself, with words that say so. Crisol calls such a run a small fix. It does not stop for you to read the specification. A request without words of approval is not an approval.

## A specification page

This picture shows the page that you approve. It is one of the [example pages](skills/crisol/assets/examples/), and its content is invented. GitHub shows only the source of these pages, so open them from a clone in a browser.

![An example specification page with its five parts: what you get, what we agreed, the acceptance criteria, what is not in this change, and the run](docs/images/spec-with-screen.png)

## The nine stages

Each stage leaves a result. The [run lifecycle](docs/manifesto/crisol-1.3.0.md#run-lifecycle) in the manifesto defines them.

| Stage | Who | Result |
|---|---|---|
| 1. Ready check | Agent | A record that the product starts, that the agent can operate it, and that the tests can run |
| 2. Discussion | Agent and you | Decisions on what the request leaves open |
| 3. Specification | Agent | One page with the change and its acceptance criteria |
| 4. Approval | You | Your words, on record |
| 5. Plan and analysis | Agent and analyzer | Deep runs only: a plan that the analyzer, a review agent, has examined |
| 6. Implementation | Agent | The change, built test-first. Each test failed before its code existed |
| 7. Verification | Agent | A status and evidence for each acceptance criterion |
| 8. Review | Reviewer | Findings, their resolution, and one review of the fixes |
| 9. Delivery | Agent | One commit, pushed, and an open merge request |

A deep run adds stage 5. The agent chooses short or deep, and you can change the choice.

## The two enforced rules

The CLI [enforces two rules](docs/manifesto/crisol-1.3.0.md#enforced-rules):

1. The agent must not implement without an approval on record. If the approval or the specification is not on record, the CLI rejects `test-fails`, `test-passes`, and `stage-done` for every stage after the approval. The CLI also rejects an approval without your words.
2. The record of a failing test must come from a test that fails. The CLI rejects `test-fails` when the test passes.

A rejection says what is missing or what to correct. The CLI does not reject the record of a failed check or of a failed acceptance criterion.

The CLI cannot read the conversation. It stores the words that the agent passes as your approval. Compare them with what you wrote.

## What was tested

This table states what was tested with each example. The tests of Kiro used version 1.1.0. The session with Claude Code 2.1.358 used version 1.3.0, and the other tests used version 1.0.0. It is not a promise of support for a product.

| Product | Tested | Not verified |
|---|---|---|
| Claude Code | One installation and one short run with version 2.1.355. One run with version 2.1.358, up to the request for the approval, which the agent started itself | A deep run, the stages after the approval with the released CLI, what the agent does when nobody is present to approve, and a run in which the agent itself pushes and opens the merge request. The run with version 2.1.355 used the CLI from before two later fixes |
| Grok (terminal) | Version 1.0.112 lists both skills and both review agents | A full run, and whether a review agent keeps the tool limits of its file |
| Kiro CLI | Version 3.14.0 loads both skills from `.agents/skills/` and both review agents. One short run and one deep run, up to the push of one commit | An interactive session. The stop for the approval held in the run whose request asked for it. In the other run, with nobody present, the agent recorded the request as the approval |
| Kiro IDE | Version 1.7.76 loads both skills from `.agents/skills/` and both review agents. One short run, up to the push of one commit, and one deep run, up to the start of the implementation | A complete deep run, and which copy a chat uses when a skill is in two folders |
| Antigravity | Nothing confirmed. `agy agents`, version 1.6.4, lists no agent | Whether the skills and the review agents load, and a full run |

The unit tests of the CLI pass on macOS with Python 3.9.6, 3.12.16, 3.13.18, and 3.15.3. The CLI is not tested on Linux or Windows. No product was tested on Windows, and the desktop app of Grok Build was not tested.

[What was tested](docs/what-was-tested.md) describes the tests, the results, where the agent did not follow the method, and [what is not verified](docs/what-was-tested.md#what-is-not-verified).

## Work on this repository

[`AGENTS.md`](AGENTS.md) describes the layout, the generated files, and the test commands. The [changelog](CHANGELOG.md) lists what each version contains.

## Support and contributions

- Support: to report a problem, open an issue. There is no promise of an answer. For a vulnerability, follow [`SECURITY.md`](SECURITY.md).
- Contributions: no contributions for now.

## Licence

This repository is under the [MIT licence](LICENSE).

The writing skill, [`skills/crisol-writing/`](skills/crisol-writing/), is an edited copy of two skills of pstack, `technical-writing` and `unslop`. They are under the MIT licence. The folder holds the [licence and copyright notice](skills/crisol-writing/LICENSE) and the [source, version, and list of edits](skills/crisol-writing/SOURCE.md).
