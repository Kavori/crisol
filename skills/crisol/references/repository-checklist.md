# Crisol 1.3.0: repository checklist

The preparation of a repository is not part of the method. It is separate work before the first run, and it differs per repository. The method provides the checklist of what a repository contains, so that a run is effective.

In Crisol 1.3.0, the summaries of a repository reside in `docs/changes/`, and the working directory of a run is `.crisol/` at the root of its worktree.

| # | Item | A run uses it for | How to check |
|---|---|---|---|
| 1 | The instruction file for agents, `AGENTS.md`, under 200 lines. The limit exists because a longer file consumes context in every session and is followed less reliably | The rules of the repository that every agent reads | The file is at the root of the repository, and its length is within the limit. It holds the commands for lint, for type checking and for a single test file, and it states what not to modify. It names the layers of the repository |
| 2 | The run skill | The ready check, the checks and the verification | Its name has the form `run-<name>`, and it has fewer than 150 lines. Its commands run from a fresh worktree, and one behaviour is demonstrated on the running product |
| 3 | A test suite that runs per worktree | The test pairs and the checks | The test command of the run skill runs in a fresh worktree |
| 4 | A layer document next to the code of each layer | Context that the code does not show | Each layer that the instruction file names has its document |
| 5 | The repository standards: for comments, for titles, and for each design topic that the repository has | The work of the agent and the review | One file per topic, with the default text or the repository's own rule |
| 6 | The design source, for a repository with a user interface | The review of a screen | The instruction file names it |
| 7 | The list of the areas that require context beyond the code. Examples are infrastructure, deployment, money and deep business rules | The agent knows where it must ask first | The list is in the instruction file, and it names the person who is responsible for each area |
| 8 | The tools that verification requires for the stack, for example a browser or a simulator | The verification | The run skill names them |
| 9 | The files of the method, where each agent product of the repository reads them | The run itself | The files match the files of the version, by checksum or by comparison |
| 10 | The two ignore rules for the working files | The working files stay out of git | The working directory is in `.gitignore` and in `.git/info/exclude` of the clone |

The repository checklist has the following rules.

1. The repository checklist prevents no run. Two conditions determine whether a run can start, and the ready check examines both: the environment starts and the tests can execute.
2. An agent or a person can go through the checklist at any time. The result names each item as present, missing or not applicable, and the pass changes no file.
3. The same pass lists the open lessons and debts of the summaries, with their age. A person who maintains the repository decides which of them are resolved, and a run then changes their prefix to `- done:`.
4. The installation of the method is manual. A person or an agent copies the files of the version into the repository, the same copy in every repository, and adds the two ignore rules. The default is a copy and not a link. The folder for skills and for agent files differs per agent product, and each version of the method sets it in its installation instructions.

## The run skill

The run skill is one skill in the repository. It describes how to run the product, and it is distinct from the Crisol skill, which describes the method. The repository owns the run skill and its scripts. They are not part of what Crisol installs.

The run skill contains the following items:

- how to start and stop the product;
- how to check the health of the product;
- the commands for the tests and for the build, and whether a run is permitted to execute the build;
- what a new worktree requires;
- how to reach the product;
- how to sign in, with the name of the credential source and without any credential value;
- how to demonstrate a change, with one worked example;
- for a library or a command-line tool, how to build the artifact and call it from outside, which is also its health check;
- how to capture evidence, for example a screenshot, or the rows that a request wrote;
- which tools the verification requires, for example a browser or a simulator;
- what not to run;
- which pitfalls are known.

The run skill has the following rules.

1. Its name has the form `run-<name>`. A repository must not name it `verify`. At least one agent product can run a skill of that name before every commit, which is more than one verification per run.
2. It has fewer than 150 lines, so that a run reads it in full.
3. An agent writes the first version from the files of the repository and then executes it from a fresh worktree. A run skill that has never been executed is a draft.
4. A map of the features of the product, when a repository keeps one, is a set of separate files next to the run skill. It does not count toward the 150 lines.

The run skill names every command that a check of the method executes: the health check, the test command and the build command. The instruction file holds the commands for lint, for type checking and for a single test file, and states what not to modify. The agent supplies the command for a single test file when it calls `crisol test-fails`.

## Lessons and debts

Each lesson and each debt is one line with a fixed prefix, `- lesson:` or `- debt:`, in part 6 at the end of the summary file. These lines are part of the description of the merge request, so the person who reads it sees what the change leaves open. A debt must name a date.

The summaries of a repository reside in one directory. One search over them lists every open debt and every lesson that is not yet applied. A pass through the repository checklist performs that search. The run that resolves a line must change its prefix to `- done:`. Lessons and debts are stored in the summaries and in no other place.
