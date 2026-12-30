# Crisol 1.1.0: default standard for titles

This file holds one default standard of Crisol 1.1.0. The Crisol method states when a default applies and how a repository replaces it. This is the first version of the standard.

With a squash merge, the title of the merge request is often the only text of the change in the log of the target branch. The standard therefore requires a title that states the change. The reason for the change is in part 2 of the summary, which is committed with the change. A commit body is optional, and the standard has no rule for it. The standard has the following text.

```
Titles
1. A change has one title: the title of the merge request. When the merge
   request opens, its one commit has the title as its subject.
2. Form: type(scope): text. The text starts with a verb in the imperative,
   in lowercase, with no full stop. The whole title has at most 72
   characters. Its language is the language that the repository sets.
3. For a feat or a fix, the text states what is different for whoever uses
   the code after the merge. It does not state what was done to the code.
4. A feat names the new capability and who gets it. A fix names the wrong
   behaviour that stops, and what triggered it.
5. The type follows the effect. A feat adds a capability. A fix corrects
   wrong behaviour. A change with no change of behaviour is a refactor,
   perf, test, docs, build or ci, or another type that the repository lists.
6. The scope is an area that a reader of the log knows: a module, a screen,
   an interface. It is not a ticket, a phase, a branch or a file.
7. The text holds no ticket number, phase name, rule number, code name,
   review round or branch name. It holds no word that names an activity or
   a category in place of the change, such as "follow-ups", "improvements",
   "hardening", "cleanup", "updates" or "fixes".
8. When a truthful title must join behaviours that are not related, the
   change is more than one change.
9. A breaking change has "!" before the colon.
Test: cover the diff and read only the title. The title fails if the reader
cannot say what is now different, or if it would fit another change of this
repository.
Weight: a breach of only lines 2, 6 or 9 goes to the list of improvements.
Every other breach blocks, and so does a title that fails the test.
```

The following examples show two titles. Their content is invented.

```
feat(signup): require a bot check from anyone who signs up by e-mail
fix(checkout): stop a second charge when the pay button is clicked twice
```

The agent and the reviewer apply the standard by the following rules.

1. Already in the discussion, the agent tries to state the request as one title. When it cannot write one truthful title, it states this and proposes how to divide the request.
2. The agent writes the title from the final change, after verification. After a fix that follows the review, or after a commit for review comments, the agent corrects the title when the change is no longer what the title states.
3. The reviewer applies the test to the title. The reviewer reports one finding, named "Title", with the line number of the standard.
4. When the reviewer finds a breach of line 8, the agent escalates, because dividing the change departs from what was approved.
