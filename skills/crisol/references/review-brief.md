# Crisol 1.1.0: the brief to a review agent

Read this file before you write a brief to the analyzer or to the reviewer. A review agent starts with a fresh context and does not see the Crisol skill, the conversation or your reasoning. The brief is all it knows, so write it for a reader who has seen none of the work, with the outcome first.

## What every brief holds

1. The role, in one line: the analyzer, which examines the specification and the plan of a deep run once; or the reviewer, which examines the completed change once and then the diff of the fixes once.
2. The paths to read first.
3. The material, by path or as text, as listed below for the role.
4. What to return: the findings, and nothing else.

Name every file by its full path from the root of the repository. A review agent cannot guess a path.

## The analyzer

- The specification page, `.crisol/spec.html`.
- The plan, `.crisol/plan.md`.
- The owner's decisions after the approval, if there are any.
- Its three questions: does the plan contradict an external contract or an approved decision; does a planned test fail to cover a risk that the specification states; can the tasks be built?

## The reviewer, first round

- Everything that changed after the approval: the command that shows the diff against the untouched branch, or the diff itself.
- The specification page and the owner's decisions after the approval.
- The evidence, with every acceptance criterion and its result status, including a criterion with no evidence.
- The title, `.crisol/title.txt`.
- For a change with a screen: the screenshots and the declared design source.

## The reviewer, review of the fixes

- Only the diff of the fixes, and the title if you changed it.
- The findings of the first round, with how you resolved each one.

The reviewer raises nothing outside the diff of the fixes.

## An example

```
Role: reviewer, first round.
Read first: <the paths to read first>, docs/standards/.
Change: git diff main...HEAD. Specification: .crisol/spec.html. Owner's decisions
after the approval: none. Evidence: .crisol/evidence/; AC1 passed (screenshot ac1.png),
AC2 passed (request and response in ac2.txt), AC3 not checked (seen only in production).
Title: .crisol/title.txt. Return the findings, and nothing else.
```
