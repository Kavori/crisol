# Crisol 1.2.0: summary template

Read this file before you write the summary. Write the summary in the language that the repository sets.

A run produces one summary file, which is committed with the change. The summary is the description of the merge request on GitLab, or of the pull request on GitHub. It describes the change and not the merge request: it contains no link, number or status of the merge request, so its content stays valid.

Like the specification page, the summary is short and written to be read. It has fixed parts, with fixed names, in a fixed order, so that a reviewer who has read one summary knows where to look in the next. The first two parts fit on the first screen.

| Part | Name | Content | Present |
|---|---|---|---|
| 1 | What changes | One or two sentences that state what is different after the merge, and for whom. Then one line that names where to look first. When the change breaks a client, part 1 starts with a warning block that states what the client must change | Always |
| 2 | Why | The problem that the change solves, written for a reader who has seen none of the work. A reference to another change does not replace the reason | Always |
| 3 | Verification | The heading carries the count of verified criteria, which the CLI writes from the recorded results. A table follows, with one row per acceptance criterion: its number, the criterion, how it was demonstrated, and its result status. One line then gives the result of the tests, in numbers where the test command reports them, next to the result on the untouched branch. A test that fails is named, with its cause | Always |
| 4 | Risk and rollback | What a deployment must know: a migration, a setting, a flag, the parties affected, and how to revert. The part says "None" when there is nothing to state | Always |
| 5 | Decisions and findings | The records of the run, one line each. They are the decisions that the agent made without the owner after the approval, the changes after the approval, and the review findings with their resolution. They also include each failure of a tool, of a check or of Crisol itself. The last kind is what the change leaves out on purpose, when a reviewer could take it for an omission | Only the lines that apply |
| 6 | Lessons and debts | One line per lesson or debt, in a fixed form | Only when there is one |

Wherever a rule of the method requires that the summary records, states or names something, the record is one line in part 5, and only when the event occurred. The decisions in part 5 come from the list of the agent's decisions. Each line states what the agent decided, and why. A decision of the owner after the approval is a line of its own, and it quotes the owner's words. In a small fix, part 5 lists every decision of the run.

The summary has no title line. The title of the merge request is the reviewed title. When no criterion passed, part 1 states it first, after any warning block. The summary must not contain what the merge request already shows, such as the size of the diff or a list of files. It must not contain an account of how the work went, a number on which no reader acts, such as the duration of a stage, or a heading without content.

The following example shows a summary. Its content is invented.

```
## What changes

Bots can no longer create accounts through the e-mail sign-up form. A person now passes a bot check before the sign-up button works.

Look first at the sign-up form and at `api/signup/`.

## Why

In the first week of December, about 400 accounts a day came from scripts, and each one received the welcome coupon. The form had no check that a person was present.

<!-- crisol:count ## Verification: {verified} of {total} acceptance criteria -->
## Verification: 5 of 6 acceptance criteria

| # | Criterion | Shown by | Result |
|---|---|---|---|
| AC1 | The check sits above the button, and the button stays off until the check passes | Screenshots | Passed |
| AC2 | A sign-up with no passed check is refused and creates no account | A request to the local API | Passed |
| AC3 | A sign-up with a passed check creates the account and sends the coupon | Browser and mail catcher | Passed |
| AC4 | With the check service down, sign-up is refused with the outage message | Service switched off locally | Passed |
| AC5 | A passed check counts for one attempt only | The same check sent twice from the form | Passed |
| AC6 | Failed checks are counted on the metrics dashboard | Seen only in production | Not checked |

Tests: 412 passed and 0 failed. On the untouched branch: 406 passed and 0 failed.

## Risk and rollback

One new setting, `SIGNUP_CHECK_TIMEOUT`, with a default of 3 seconds. No migration. While the check service is down, nobody can sign up by e-mail. To revert, revert this commit. No data needs repair.

## Decisions and findings

- Decided by the agent: the outage message reuses the wording of the payment outage, so that the product has one wording for an outage.
- Changed after approval: the wait for the check service is read from the settings of the product. The specification had a fixed value.
- Review: one blocking finding. A check was marked as used before the service confirmed it. Fixed, and the reviewer examined the fix.

## Lessons and debts

- lesson: The first version waited for the check service with no limit. Prevented by: a lint that requires a timeout on every outside call.
- debt: The partner login has no bot check yet. Agreed as its own change, week of 2026-12-28.
```

## The count line

Part 3 starts with a marker line that holds the whole heading as a template, with `{verified}` and `{total}`. `crisol stage-done review` writes the heading with the numbers on the line after the marker, and replaces that line on a repeated call. The marker stays in the file; both platforms hide it. Write the heading in the language of the repository, with the numbers in its natural order:

```
<!-- crisol:count ## Verification: {verified} of {total} acceptance criteria -->
```

When the repository has its own summary template (`summary-template` in `docs/crisol/settings.md`), the marker is the first line of the file, and the CLI writes the count there. When the CLI cannot write the count, write it yourself and add a line to part 5 that the count is your own.

The total counts each criterion on the page, plus each criterion with a new number that the owner added after the approval. A criterion that the owner removed keeps its number, with the status "not checked" and a note. A criterion with no record counts as "not checked".

## Rendering on GitLab and GitHub

The summary is one file that renders correctly on both platforms. It uses only the Markdown that the two have in common, and it follows these rules.

1. The name of each part is a heading of the second level. The file has no heading of the first level, because the platform shows the title above the description.
2. A paragraph is one line. A line break inside a paragraph renders differently on the two platforms.
3. A table has an empty line before it and no empty cell.
4. Long evidence, such as an output, goes in a collapsed block, with an empty line before and after its content.
5. A reference to a merge request, a pull request or a commit is a full URL. An issue of the same project can be closed with "Closes #" and its number.
6. No line starts with "/", because GitLab runs such a line as a quick action when the description is saved. A name or a number with one of the signs "@", "~", "%", "$", "!" or "&" in front appears only in a code span. A platform turns such text into a reference or a notification. The marker of a warning block is the one exception.
7. A warning block has the bare form `> [!WARNING]`. The summary uses it only for a change that breaks a client.

## Pictures and diagrams

A diagram is a Mermaid block, which both platforms render, and it is part of the summary file. A picture is not part of the file. When the change has a screen and a picture shows what text cannot, the agent attaches a screenshot with the client of the hosting platform. The client adds the picture after the text of the description. Each picture has alternative text, where the client supports it. The agent must not attach a picture that shows a secret or personal data. If an upload fails, the summary describes in words what the picture showed, and the run continues.

## Lessons and debts

Each lesson and each debt is one line with a fixed prefix, `- lesson:` or `- debt:`, in part 6 at the end of the summary file. These lines are part of the description of the merge request, so the person who reads it sees what the change leaves open. A debt must name a date.

The summaries of a repository reside in one directory. One search over them lists every open debt and every lesson that is not yet applied. The run that resolves a line must change its prefix to `- done:`. Lessons and debts are stored in the summaries and in no other place.

Each lesson line must name the measure that prevents the mistake. The preferred measure is code or a script, then a check or a test, and last a text file. A lesson that recurs moves one level higher in that order.
