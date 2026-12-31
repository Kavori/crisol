---
name: crisol
description: Runs one change to this repository with the Crisol method, from a ready check through a discussion, an approved specification page, test-driven implementation, verification on the running product and an independent review, to one commit and an open merge request. Use it for every change to this repository, from the smallest to the biggest. Start a run yourself for any change you are given, even when the request does not name Crisol. The request does not approve the specification: stop at the specification page until the owner approves it.
metadata:
  version: "1.3.0"
---

# Crisol

A run delivers one change. It has nine stages and one planned stop, the approval of the specification page. Every change is a run, from the smallest to the biggest, and each stage is as large as the change: for a fix of two lines, each part of the page is a line or two. Start a run yourself for any change you are given, even when the request does not name Crisol; you are its only author.

A run requires a test pair for each behaviour that it adds or fixes. Each test names the behaviour or the defect that it detects; a test that names neither is not written. The key rules of this repository are in `AGENTS.md`, and no other agent relays them to you.

## The CLI

Call the CLI from the root of the repository, in the form shown at each step: `.agents/skills/crisol/scripts/crisol <command>`. It keeps the records of the run and prints the next call. Exit 1 is a rejection: it says what is missing, so get the approval in the conversation or correct the test. If a rejection of `test-fails` is wrong, run the test command directly, and the summary states the reason. Exit 0 also comes with a recorded failure or a "could not run" result, so read the message. Exit 3: the CLI could not complete its step. When a call fails, do the step by hand and add one line to part 5 of the summary; for the approval, that line quotes the owner's words. After a compaction of your context, run `.agents/skills/crisol/scripts/crisol status` first.

Working files go in `.crisol/`, which git ignores: `spec.html`, `plan.md`, `title.txt`, `evidence/` and `review/`. The summary is `docs/changes/<date>-<run>.md`, the path that `start` prints, and it is the only file of its own that a run adds. Reference files are in `.agents/skills/crisol/references/`.

Before `start`, give the run its own worktree and branch, named after the run, from the default branch. When the session already is in a worktree of its own for this change, use it and create no other.

## 1 Ready check

Run `.agents/skills/crisol/scripts/crisol start <run>`. Start the product as the run skill (`run-<name>`) describes, then on the untouched branch run `.agents/skills/crisol/scripts/crisol record-result check health -- <health command>` and `.agents/skills/crisol/scripts/crisol record-result check tests -- <test command>`, then `.agents/skills/crisol/scripts/crisol stage-done ready-check`. When `start` reports a checksum mismatch, the summary names it.

Show that the product can be operated: a process that answers is not enough. A failing test on the untouched branch does not stop the run. When the product does not start or the tests cannot run at all, stop here, say what is missing and name its item in `references/repository-checklist.md`. The owner can override; record that with `.agents/skills/crisol/scripts/crisol record-decision --owner "<owner's words>" "override: <what continues>"`, and the summary records the override. Without a run skill, find a health check yourself; if it passes, continue and write a debt line for the run skill.

## 2 Discussion

Read the code and its history before you ask, because the owner should answer only what the code cannot. Ask only for the owner's decisions: a choice about the product, or a preference that no code or short experiment settles. Name what the request does not cover and each choice with a consequence. Keep each question short, with its options and their consequences. When the product has no question dialog, ask in the conversation. Make minor decisions yourself and list them on the page. Try to state the request as one title; when one truthful title is impossible, say so and propose how to divide it. A small fix can go without a question. Then run `.agents/skills/crisol/scripts/crisol stage-done discussion`.

Before the page, check what the verification of this change needs, such as a browser, a simulator or seed data, and record it with `.agents/skills/crisol/scripts/crisol record-result check verification-needs <passed|failed> "<note>"`. When an item is missing, the status is "failed" and the note names the missing items. If an item is missing, do not write the specification or implement the change: report what is missing and what you attempted. The owner can override this check too, with the same call as in the ready check.

## 3 Specification

Copy `references/spec-page-template.html` to `.crisol/spec.html`, fill it by hand, open the example in `assets/examples/` closest to the change, and look at the rendered page before you present it. Choose the depth, short or deep, from the number of files and your own criteria, and give the reason in one line. If the owner specifies a different depth, use it; the summary records that. Mark each AC that cannot be shown locally. Repository settings come from `docs/crisol/settings.md` and `docs/crisol/colours.css`. Run `.agents/skills/crisol/scripts/crisol stage-done specification`, then give the owner the full path of the page on a line of its own, as a link that opens it.

## 4 Approval

Stop at the page and wait for the owner's approval in the conversation. The request for the change is not the approval. Write no test file and no code until the approval is on record: the approval fixes what the tests prove. When the owner has the page and tells you to start, record those words as the approval first. Pass the owner's words exactly: `.agents/skills/crisol/scripts/crisol stage-done approval "<owner's words>"`. If the answer changes a decision, update the page first, then record the approval.

Small fix: when the owner states the approval with the request or during the discussion, record those words as soon as the ready check is on record. Only the owner makes a run a small fix; a request without words of approval does not, however small the change is. Write the page anyway, without waiting for it to be read; part 5 of the summary quotes the words and lists every decision of the run. When a question that belongs to the owner arises after such an early approval, escalate.

From the approval to the delivery, record each decision that the page does not cover: `.agents/skills/crisol/scripts/crisol record-decision "<what>" "<why>"`.

## 5 Plan and analysis (deep runs)

Write `.crisol/plan.md`. The plan is your working file, and the owner does not approve it, so do not stop for it. Have the analyzer, a review agent with a fresh context, examine the page and the plan once, with a brief written from `references/review-brief.md`. A finding is a claim: check it against the code and correct the plan where it holds. A finding that touches what was approved is an escalation. Then run `.agents/skills/crisol/scripts/crisol stage-done plan`.

## 6 Implementation

For each behaviour, write the test first, then run `.agents/skills/crisol/scripts/crisol test-fails <id> -- <single-test command>`. Write the code, then run `.agents/skills/crisol/scripts/crisol test-passes <id> -- <single-test command>`. A pair passes only when the same command, compared as text, failed before the code and passes after. A test that cannot load is "could not run", not a failing half: when the test imports code that does not exist yet, create that code with no behaviour, so that the test runs and fails on its assertion, then call `test-fails` again. Name in each test the behaviour or the defect it detects.

Record each decision that the page does not cover when you make it: `.agents/skills/crisol/scripts/crisol record-decision "<what>" "<why>"`. Call a failure pre-existing only with evidence: put the code before the change in `.crisol/before` with `git worktree add --detach .crisol/before <base commit>`, run `.agents/skills/crisol/scripts/crisol record-result check before-<id> -- "cd .crisol/before && <single-test command>"`, then remove that worktree; the summary names that record. A change to a layer updates its layer document in the same change. Read the standard of a topic before you write code on it. Then run `.agents/skills/crisol/scripts/crisol stage-done implementation`.

## 7 Verification

Show each AC on the running product in the local environment, on the path of a real user, because a shortcut proves only the shortcut. Keep the evidence in `.crisol/evidence/`. A library is installed into a fresh consumer project in `.crisol/`; a command-line tool runs as an installed command. The evidence is the command and its output. Tests alone do not verify an AC. A decision of this stage, such as how you reach the product, is recorded with `.agents/skills/crisol/scripts/crisol record-decision "<what>" "<why>"`. Record each AC: `.agents/skills/crisol/scripts/crisol record-result criterion AC<n> <passed|failed|could-not-run|not-checked> "<note>"`. Run the test and build commands of the run skill again: `.agents/skills/crisol/scripts/crisol record-result check tests -- <test command>` and `.agents/skills/crisol/scripts/crisol record-result check build -- <build command>`; a command the run skill does not name or permit is recorded as "not checked". When an AC cannot pass, escalate and wait: the owner changes the AC, accepts the delivery with it marked "failed", or stops the run. When the owner stops the run, stop the processes you started and open no merge request. Then run `.agents/skills/crisol/scripts/crisol stage-done verification`.

## 8 Review

Write the title into `.crisol/title.txt` by `references/standard-titles.md`. Have the reviewer, a review agent with a fresh context, review the change once, with a brief written from `references/review-brief.md`. Store its text unchanged in `.crisol/review/`. Assess each finding against the code before you act: fix what you confirm, with a test pair, and record why you set a finding aside with `.agents/skills/crisol/scripts/crisol record-decision "<what>" "<why>"`. When the reviewer has no shell, run its failing input with `.agents/skills/crisol/scripts/crisol record-result check finding-<round>-<n> -- <command>`; "failed" confirms it. After the fixes, run `.agents/skills/crisol/scripts/crisol record-result check tests -- <test command>` and `.agents/skills/crisol/scripts/crisol record-result check build -- <build command>` again, then have the reviewer examine only the diff of the fixes, once. Fix a new blocking finding with a pair and run those two calls again; no further review follows, and the summary says so.

Write the summary from `references/summary-template.md`; part 5 lists the decisions on record. Then run `.agents/skills/crisol/scripts/crisol stage-done review`, which writes the count.

## 9 Delivery

When the merge request opens, the branch holds one commit for the change, with the reviewed title as its subject. Push it. When you cannot push, stop at the commit: do not call `.agents/skills/crisol/scripts/crisol stage-done delivery`, and name the remaining steps to the owner. Open the merge request for review, not as a draft, with the summary file as its description: pass the file, do not retype it. Attach screenshots as the summary template says. Run `.agents/skills/crisol/scripts/crisol stage-done delivery`. The run is complete when the merge request exists. Do not open a second merge request. While the worktree exists, handle review comments in the same run: one more commit, the summary updated, `.agents/skills/crisol/scripts/crisol stage-done review` again if a result changed, the file passed again to the same merge request with the pictures attached again, the new title set if you corrected it, then `.agents/skills/crisol/scripts/crisol stage-done delivery` again. Stop the processes you started, and no others.

## Escalation

After the approval, continue without the owner. Escalate when, in your assessment, a matter requires a decision of the owner. The method names four such cases: the matter is outside what was approved; an AC cannot be built as approved; the environment stops working so nothing can be verified; a step would destroy something hard to restore. A matter is outside when it adds, changes or removes an AC, changes an answer in part 2 of the page, or includes something in part 4. An addition that serves an approved AC and does none of these is inside. Record the owner's answer, or an addition the owner asks for, with `.agents/skills/crisol/scripts/crisol record-decision --owner "<owner's words>" "<what changes>"`, and leave the approved page as it is. Decide everything else yourself and record it.

## Standards, run skill and other skills

Repository standards are in `docs/standards/`. A topic with no file there uses the default in `references/`: `standard-comments.md` and `standard-titles.md` for every change, and `standard-sql-tables.md`, `standard-http-api.md` or `standard-layering.md` when the change adds or modifies a table, a route or a module. When a run establishes a fact about running the product, add it to the run skill in the same change. Another skill of the repository can support a stage; Crisol alone sets the stages, gets the approval, commits and delivers. Write every text for a person with the skill `crisol-writing`.

## Reference files

- `references/spec-page-template.html`: at the specification.
- `references/review-brief.md`: before each brief to the analyzer or the reviewer.
- `references/summary-template.md`: before the summary.
- `references/standard-*.md`: before code on that topic, and before the title.
- `references/repository-checklist.md`: when the ready check fails, or when the owner asks for a pass.

Each brief to a review agent names these paths to read first, and asks for the findings in the form that `review-agent-rules.md` sets: `.agents/skills/crisol/references/review-agent-rules.md`, `.agents/skills/crisol/references/reviewer-questions.md` (reviewer only), `docs/standards/`, and each `.agents/skills/crisol/references/standard-*.md` that covers the change without a file in `docs/standards/`. Start each review agent with the model and the effort setting of this session.

## Known pitfalls

- A run skill named `verify` can run before every commit; name it `run-<name>`.
- A summary line that starts with `/` runs as a GitLab quick action.
- Record the approval only from the owner's words in the conversation, not from your own summary of them.
