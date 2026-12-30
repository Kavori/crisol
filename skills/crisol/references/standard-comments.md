# Crisol 1.0.0: default standard for comments

This file holds one default standard of Crisol 1.0.0. The Crisol method states when a default applies and how a repository replaces it. This is the first version of the standard.

The comment standard has the following text.

```
Comments
1. A comment never restates the code. The code says what it does, and a copy goes stale.
2. A file, a function, a method or a class may have a doc comment of one or two lines
   with its core information: what it is for, and what a caller must know.
   It is allowed, not required.
3. Inside a body there is no comment. One exception: a single line for a constraint
   from outside that the code cannot show, such as a quirk of a vendor or a platform,
   with its reason or its link.
4. A comment never records the conversation or the change ("as requested",
   "no longer", "for now"), and never excuses a workaround in our own code.
5. No commented-out code, no TODO, and no id of a plan, a review or a run.
   What is owed goes to a card or to a debt line of the summary.
6. A change that makes a comment false deletes it, or corrects it where
   lines 2 and 3 allow a comment.
7. The reason for a change goes to the commit message or the merge request.
   A decision goes to the decision record, where the repo has one.
8. Outside this standard: generated files, license headers, and comments
   that a tool reads, such as a directive for a linter or a type checker.
Weight: a breach of lines 4 to 6 blocks. A breach of only lines 1 to 3
goes to the list of improvements.
```

The reviewer applies the comment standard by the following rules.

1. The reviewer examines the comments that the change adds or edits, and any comment that the change made false. It does not examine the other comments of a file that the change modifies.
2. A misleading comment is a blocking finding. Such a comment records the conversation, excuses a workaround, holds commented-out code, carries an identifier of a plan, a review or a run, or is false. A comment that violates only the form belongs to the list of improvements, and the agent deletes it when it confirms the finding.
3. The reviewer reports one finding per change, named "Comments", with the line number of the standard and every location.
4. The reviewer must not ask for a comment to be added.
5. For a comment that excuses a workaround, the finding names the code and not only the comment. When the reviewer can demonstrate a failure, the code is the defect. When it cannot, the agent deletes the comment and writes a debt line. Deleting only the comment conceals the workaround.
