# Crisol 1.3.0

Crisol is a specification-driven method for delivering a software change with a coding agent. A run of the method has nine stages and at most one planned stop: the approval of the specification. Before the approval, the agent confirms that the repository is ready, clarifies the request in a discussion with the owner, and sets out a specification page based on that discussion. After the approval, the agent implements the change with test-driven development (TDD) and verifies every acceptance criterion against the running product. It then submits the change to an independent review and opens a merge request.

## Scope and conventions

This document specifies the complete method: its principles, roles, stages, artifacts, command-line tool and repository requirements. It addresses the people who direct runs, who maintain a repository that uses Crisol, or who maintain Crisol itself. The rules of a section are numbered, so that a rule can be cited by its section and its number, for example "Verification, rule 2".

Every change that an agent makes to a repository goes through Crisol, from the smallest to the biggest. Each stage is proportionate to the change, so a fix of two lines is still a run. The preparation of a repository and the installation of the method are outside a run.

The document is normative as a whole. A sentence in the present tense states how a run proceeds or what the CLI does.

## Principles

The method has ten principles.

| Principle | Statement |
|---|---|
| Readiness before discussion | The agent confirms that the environment starts and that the tests can execute before it asks the owner anything |
| Discussion before specification | The agent reads the code and resolves gaps and choices with the owner, so that the specification records decisions and contains no open question |
| One specification page | One page defines the change. It has the same parts in the same order for every change, and its length follows the change |
| One approval | A run has at most one planned stop. The owner approves the specification page. The owner can instead give the approval with the request or during the discussion, and the run is then a small fix. After the approval the agent completes the run, and it escalates only what requires a decision by the owner |
| One author, independent review | One agent writes the specification, the plan and the code, because the three share one context. Review agents examine the work with a fresh context, which does not contain the author's reasoning. Review agents have no edit tool |
| Decisions delegated to the agent | The method states goals and reasons. The agent determines the depth of a run, the questions of the discussion and the need for an escalation |
| Verification on the running product | The agent demonstrates each acceptance criterion on the running product, in the local environment, before the merge request exists |
| One summary | A run adds one file of its own to the repository: a short summary, which is also the description of the merge request |
| Recording before enforcement | The CLI records what happens in a run. It rejects a step in two cases: an implementation without an approval on record, and a record of a failing test when the test passes. A failed check does not stop a run. The exception is the ready check. When the environment does not start, the tests cannot execute, or what the verification requires is missing, the run does not continue unless the owner overrides it. A new check only records, and it becomes an enforced rule only in a later version, when the summaries show the need |
| Common method, repository-specific facts | A repository holds what a run executes, its standards, and the few documents that its agents read. The method is identical in every repository, and the agent obtains everything else from the code |

## Roles and terms

The following table defines the roles of a run.

| Role | Definition |
|---|---|
| Owner | The party that directs a run. The owner states the request, answers the questions of the discussion, gives the approval and receives escalations |
| Agent | The primary agent of a run and its only author. The agent conducts the discussion, writes the specification, the plan and the code, verifies the change and delivers it |
| Analyzer | The review agent that examines the specification and the plan of a deep run |
| Reviewer | The review agent that examines the completed change |
| `crisol` CLI | One script inside the Crisol skill, in short "the CLI". The agent calls it at the steps that the text of the method names. It keeps the records of a run and enforces two rules |
| Repository | The repository in which the run takes place. It holds what a run needs to know about it. See "Repository requirements" |
| Hosting platform | GitLab or GitHub: the service that holds the merge request. On GitHub, the merge request is a pull request |

The following terms have one meaning throughout the document.

| Term | Definition |
|---|---|
| Run | One execution of the method for one change. It starts with the ready check and is complete when the merge request exists. While its worktree exists, the same run also handles review comments |
| Crisol skill | The text of the method, in the form of one skill. The agent starts a run with it for any change that it is given |
| Review agent | An agent that starts with a fresh context, has no edit tool and returns text. The analyzer and the reviewer are the review agents of the method |
| Ready check | The check that the local environment starts, that the product can be operated and that the tests can execute |
| Discussion | The exchange between the agent and the owner that precedes the specification |
| Specification page | The single page that defines the change. It is based on the discussion. Short forms: "the specification" and, where no other page is meant, "the page" |
| Run configuration | The grid of eleven fields at the end of the specification page |
| Acceptance criterion | One sentence about the change that is either true or false. Abbreviation: AC |
| Approval | The owner's statement, given in the conversation, that the run can leave the specification stage. It accepts the specification page or, for a small fix, the request |
| Small fix | A run whose approval the owner gives with the request or during the discussion |
| Run depth | Short or deep. A deep run has a plan, and the analyzer examines it. A short run has neither |
| Test-driven development (TDD) | The practice of recording a failing test before the code that makes it pass |
| Pair | The two recorded results of one test: the result before its code exists, and the result after |
| Verification | The demonstration of each acceptance criterion on the running product |
| Running product | The product as its user uses it. For a library or a command-line tool, it is the built artifact, called from outside |
| Evidence | The screenshots and outputs that verification produces |
| Result status | One of four values: passed, failed, could not run, not checked |
| Blocking finding | A review finding that prevents delivery until the agent has fixed it or has recorded why it does not hold |
| Escalation | A question in which the agent requests a decision from the owner. The run waits for the answer |
| Override | A decision by the owner to continue a run after a failed ready check or with reduced verification |
| Summary | The one file of its own that a run adds to the repository. It is the description of the merge request |
| Title | The title of the merge request of a run |
| Debt | Work that a change leaves open, recorded with a date |
| Lesson | Something that a run learned, recorded with the measure that prevents the mistake |
| Working files | The files that a run produces besides the summary and the change. They reside in a directory that git ignores |
| State file | The working file that holds the state of the run. It is also the checklist of the run |
| Fingerprint | A value that the CLI derives from the content of the specification page, as approved or, in a small fix, as complete |
| Run skill | The skill of a repository that describes how to run its product |
| Repository checklist | The list of what a repository contains so that a run is effective |
| Health check | The check command of the run skill |
| Telemetry | The option that keeps a copy of the working files of a run in a directory on the machine of the run. It sends nothing over a network |
| Repository standards | The written standards of a repository against which the reviewer examines a change |
| Instruction file for agents | The file `AGENTS.md` at the root of a repository. An agent product that does not read it gets a file of its own that imports `AGENTS.md`, or the setting that makes it read `AGENTS.md` |
| Layer document | A document next to the code of one layer, which holds only what the code does not show |
| Worktree | A git worktree: a working copy of the repository on its own branch |
| Effort setting | The setting of the agent product that controls how thoroughly a model reasons |
| Local environment | The product running on the machine of the run |
| Untouched branch | The branch of the run before any change |
| Design source | What a repository declares as the reference for its screens |

## Run lifecycle

A run starts when the agent is given a change. The agent invokes the Crisol skill itself, even when the request does not name Crisol. The owner can also invoke the skill with a request. The start of a run approves nothing. The agent stops at the specification page until the owner approves it, except in a small fix, where the owner has already stated the approval. The merge is the owner's decision. Before `crisol start`, the agent gives the run a worktree and a branch of its own, named after the run, from the default branch. When the session already is in a worktree of its own for this change, the agent uses it and creates no other. A run then passes through nine stages.

![The nine stages of a run, with the approval as the one planned stop](../run-lifecycle.svg)

The following table names the actor and the result of each stage.

| Stage | Performed by | Result |
|---|---|---|
| 1. Ready check | Agent | A recorded result: the environment starts and the tests can execute on the untouched branch |
| 2. Discussion | Agent and owner | Decisions on everything that the request leaves open |
| 3. Specification | Agent | The specification page, with the run depth and its reason |
| 4. Approval | Owner | A recorded approval. This is the only planned stop, and a small fix has none |
| 5. Plan and analysis | Agent, then analyzer | A plan that the analyzer has examined. Deep runs only |
| 6. Implementation | Agent | The change, built with TDD |
| 7. Verification | Agent | A result status and evidence for each acceptance criterion |
| 8. Review | Reviewer | Findings, their resolution, and one review of the fixes |
| 9. Delivery | Agent | One commit, pushed, and a merge request that is open for review |

A short run omits stage 5. All other stages apply to every run and are proportionate to the change. For a fix of two lines, each of the five parts of the specification page is one or two lines long. When a stage is complete, the agent calls `crisol stage-done` with the name of the stage, as "The `crisol` CLI" describes.

## Stages

Each stage has one table with its purpose, its actor, its inputs and its outputs, followed by its rules.

### Ready check

The ready check establishes that the agent can work in the repository before it involves the owner. It covers the environment, the tests, and whatever the verification of the change requires.

| Attribute | Value |
|---|---|
| Purpose | Confirm that the local environment starts, that the product can be operated and that the tests can execute |
| Performed by | Agent, with `crisol start`, the run skill and `crisol record-result` |
| Inputs | The repository's run skill |
| Outputs | The recorded results, which appear in the field "Ready check" of the run configuration |

The ready check has the following rules.

1. At the start of a run, the agent calls `crisol start`, so that a failed ready check is also on record. It must then start the environment as the repository's run skill describes. On the untouched branch, it passes the health check and the test command of the run skill to `crisol record-result`. The two records state whether the environment responds and whether the tests can execute.
2. When the environment does not start, or when the tests cannot execute at all, the run must not continue past the ready check. The agent reports what is missing, and it names the item of the repository checklist when the item is on that list.
3. A test that fails on the untouched branch does not prevent the run. The check records the failure, and the run continues.
4. The check must show that the product can be operated. A process that responds is not sufficient.
5. `crisol record-result` records every result, including a failed one, as one line in a fixed form that names each missing item. A search over these lines shows how often a repository fails the check.
6. After the discussion and before the specification, the agent must also check what the verification of this change requires, for example a browser, a simulator or seed data. This requirement is known only after the discussion. If an item is missing, the agent must not write the specification or implement the change. It reports what is missing and what it attempted. It records the result with `crisol record-result` as the check `verification-needs`. For a missing item, the status is "failed", and the note of the record names each missing item.
7. If the check itself is wrong, or if the owner accepts a run with reduced verification, the owner can override the result. The agent records the owner's words with `crisol record-decision --owner`, with "override:" before what continues. The summary records the override.
8. At the end of the run, the agent must stop the processes that it started, and no others.

### Discussion

The discussion resolves what the request leaves open. It precedes the specification so that the specification records decisions.

| Attribute | Value |
|---|---|
| Purpose | Resolve the gaps in the request and the choices that have consequences |
| Performed by | Agent and owner |
| Inputs | The request, the code and the history of the code |
| Outputs | The owner's answers, and the decisions that the agent made itself |

The discussion has the following rules.

1. The agent must read the code before it asks. It obtains from the code and its history everything that they can provide.
2. The agent must ask the owner only for decisions that belong to the owner. These are a choice about the product, or a preference that neither the code nor a short experiment can determine.
3. The agent must state what the request does not cover, and the choices that have consequences.
4. Each question is short. It gives the options and the consequence of each. The detail belongs on the specification page.
5. The agent makes minor decisions itself and must list them on the specification page.
6. A small fix can require no question.
7. When the agent product has no question dialog, the agent asks in the conversation.

### Specification

The agent writes the specification page from the outcome of the discussion. The section "Specification page" defines the page itself.

| Attribute | Value |
|---|---|
| Purpose | Define the change, its acceptance criteria and the configuration of the run |
| Performed by | Agent |
| Inputs | The outcome of the discussion, and the page template of the method with its examples |
| Outputs | The specification page, in the working files |

The stage has the following rules.

1. The agent copies the page template, fills it by hand, and inspects the rendered page before it presents the page.
2. The agent determines the run depth, short or deep, from the number of files and from its own criteria. It states the depth and its reason in one line on the page. If the owner specifies a different depth, the agent uses it, and the summary records that.
3. When the page is ready, the agent must present it with a link that opens the rendered page in one click, so that the owner does not search for it. The link holds the full path of the page and stands on a line of its own.

### Approval

The approval is the only planned stop of a run. In a small fix, the run does not stop for it.

| Attribute | Value |
|---|---|
| Purpose | Obtain the owner's acceptance of the specification page or, for a small fix, of the request |
| Performed by | Owner. The agent records the approval with `crisol stage-done approval` |
| Inputs | The specification page or, for a small fix, the request |
| Outputs | A record with the owner's words, the time, and the fingerprint |

The approval has the following rules.

1. The owner gives the approval in the conversation. The agent passes the owner's words, exactly as given, to `crisol stage-done approval`, which records them with the time and the fingerprint. It takes the words from the conversation, not from its own summary of them. The CLI has no access to the conversation. The record therefore holds the words, and anyone can compare them with the conversation.
2. An approval with a change is one approval. If the owner's answer changes a decision, the agent updates the page and records the change. It records the approval after that, so that the fingerprint is of the page as approved. There is no second approval.
3. The owner can give the approval with the request or during the discussion. Only such an approval makes a run a small fix. The agent must not declare one. A request without words of approval is not an approval, however small the change is. The agent passes the owner's words, exactly as given, to `crisol stage-done approval` as soon as `crisol stage-done ready-check` is on record. The agent must still write the page before it implements, as the record, and the run does not wait for the owner to read it. The CLI takes the fingerprint when `crisol stage-done specification` records that the page is complete. When a question that belongs to the owner arises after an early approval, the agent escalates. Because no one has read the page in such a run, the summary must quote the owner's words and list every decision of the run.
4. The agent must not implement without an approval on record. The CLI enforces this rule. See "Enforced rules".

### Plan and analysis

A deep run adds a plan and one analysis between approval and implementation. A short run has neither, and the reviewer is then the first review agent that examines the work.

| Attribute | Value |
|---|---|
| Purpose | Find contradictions, untested risks and tasks that cannot be built, before any code exists |
| Performed by | Agent, then analyzer |
| Inputs | The approved specification |
| Outputs | The plan, in the working files, and the analyzer's findings |

The stage has the following rules.

1. The plan is a working file for the agent. The owner does not approve it.
2. The analyzer examines the specification and the plan once, with three questions. Does the plan contradict an external contract or an approved decision? Does a planned test fail to cover a risk that the specification states? Can the tasks be built?
3. A finding of the analyzer is a claim. The agent must assess it and correct the plan where the finding holds. When a finding affects what was approved, the agent escalates to the owner.

### Implementation

The agent implements the change with test-driven development.

| Attribute | Value |
|---|---|
| Purpose | Build the change so that each behaviour has a test that failed before its code existed |
| Performed by | Agent, with `crisol test-fails` and `crisol test-passes` |
| Inputs | The approved specification and, in a deep run, the plan |
| Outputs | The code, its tests, one recorded pair per test, and the list of the agent's decisions |

Implementation has the following rules.

1. The agent writes no test file and no code before the approval is on record. It must write a test before the code that it tests. `crisol test-fails` runs the test command before the code exists, and `crisol test-passes` runs it after. Each records the result as one half of a pair. A pair has passed when the same command, compared as text, failed before the code existed and passes after.
2. `crisol test-fails` rejects the record when the test passes. See "Enforced rules".
3. A test run that could not start, that crashed or that passed its time limit has the result status "could not run". It is not a failing test. A collection error and a missing command are such cases. The CLI holds the exit codes and the output signs that indicate them. A case that shows none of them is recorded as a failing test. When a test cannot load because the code that it imports does not exist yet, the agent creates that code with no behaviour. The test then runs and fails on its assertion.
4. Each test must name the behaviour or the defect that it detects. A test that names neither serves no purpose.
5. A failure counts as pre-existing only with evidence. The agent runs the same test on the code before the change, in a temporary worktree of the untouched branch, through `crisol record-result`. The summary names that record.
6. A fix that follows the review is subject to the same rules as any other change.
7. From the approval to the delivery, the agent must keep a running list of the decisions that the specification does not cover. A choice of design or of taste is an example. This is the list of the agent's decisions. Each entry is one line: what the agent decided, and why. The agent adds each entry with `crisol record-decision`. The list is a working file, and part 5 of the summary reports every entry.

### Verification

Verification demonstrates the change on the running product.

| Attribute | Value |
|---|---|
| Purpose | Demonstrate each acceptance criterion on the running product, in the local environment |
| Performed by | Agent, with the run skill and `crisol record-result` |
| Inputs | The implemented change, the acceptance criteria and the run skill |
| Outputs | A result status for each criterion, and the evidence, in the working files |

Verification has the following rules.

1. The agent must demonstrate each acceptance criterion in the local environment and keep the evidence. The run skill describes how to start the product, reach it, sign in and operate it.
2. The demonstration must use the path of a real user. An internal shortcut or an endpoint that exists only for tests is not valid.
3. Each criterion receives one result status, which the agent records with `crisol record-result`. Every check uses the same four values, and the count in the summary derives from them.
4. The agent must identify on the specification page, before the approval, each criterion that cannot be demonstrated locally. A dashboard that exists only in production is an example.
5. The agent passes the test command and the build command of the run skill to `crisol record-result` again, as the checks `tests` and `build`. The results stand next to the result of the ready check. A command that the run skill does not name, or does not permit in a run, has the result status "not checked".
6. The agent gathers the evidence, and the reviewer assesses it. The reviewer receives every criterion with its result status, so a criterion without evidence is visible.
7. When the agent cannot make a criterion pass, it must escalate, because the criterion cannot be built as approved. The run then waits for the answer. The owner can change the criterion, accept the delivery with the criterion marked "failed", or stop the run. When the owner stops the run, the agent stops the processes that it started and opens no merge request.
8. The CLI does not prevent the merge request. A criterion with the status "failed" or "could not run" appears in the summary with that status.
9. For a library or a command-line tool, the agent verifies on the built artifact, as the term "Running product" states. The agent installs a library into a fresh consumer project in the working files and calls it through its public interface. The agent runs a command-line tool as an installed command. The evidence is the command and its output. Tests alone do not verify a criterion.

### Review

The reviewer examines the completed change in one round and then reviews the fixes once.

| Attribute | Value |
|---|---|
| Purpose | Find defects, and violations of the specification or of the repository standards |
| Performed by | Reviewer |
| Inputs | Everything that changed after the approval, the specification, the owner's decisions after the approval, the evidence, the repository standards and the title |
| Outputs | Blocking findings and a short list of improvements, as text |

The review has the following rules.

1. A blocking finding is a defect that the reviewer can demonstrate: an input that fails, or a line of the specification or of a repository standard that the change violates. A line to which a standard assigns a lower weight does not block. Every other finding belongs to a short list of improvements, which does not block delivery.
2. The reviewer examines everything that changed after the approval against the specification and the owner's decisions after the approval, with the evidence and the repository standards.
3. The reviewer's first question about the tests is whether each test detects the behaviour that it names.
4. For a change with a screen, the reviewer compares the screenshots with the declared design source and compares the strings literally.
5. The reviewer examines the comments that the change adds or edits, as "Repository standards" describes, and reports them as one finding.
6. A repository adds review criteria as repository standards. The reviewer uses each standard that covers the change.
7. A finding is a claim. The agent must assess it against the code, fix what it confirms, and record the reason for each finding that it sets aside.
8. After the fixes, the agent passes the checks of the run skill to `crisol record-result` again. The reviewer then examines the diff of the fixes once, with the title if the agent changed it. The reviewer must not raise anything outside them. When this examination finds a new blocking finding, the agent assesses it as rule 7 states and fixes what it confirms, with a test pair. The agent then passes the checks of the run skill to `crisol record-result` again. No further review follows, and the summary states that this fix was not reviewed.
9. The criteria that a review agent receives are its complete criteria. A review agent must not add a check, a gate or a further round.
10. The agent must store the text that a review agent returns without changing it. A review agent returns each finding in one fixed form, which the shared rules give: an id, blocking or improvement, the place, the defect, and what shows it. Its answer ends with a count of the findings.
11. Before the review, the agent writes the title into the working files. The reviewer examines it as "Repository standards" describes.
12. When the review is complete, the agent calls `crisol stage-done review`.

A review agent gets a shell where the agent product can grant one without the edit tools. Where it cannot, the reviewer writes a failing input as a command that fails when the defect is present. The agent runs it with `crisol record-result check <id> -- <command>`. A record with the status "failed" confirms the finding, and a record of "could not run" confirms nothing. With a shell or without one, a review agent changes no file that the repository tracks. A shell can write files, so with a shell the files are protected by this rule and not by the list of tools.

#### Security and performance questions

The reviewer's instructions contain nine questions on security and performance. They are part of the same round, with the same reviewer and the same definition of a blocking finding. A question applies only when the change has the surface that the question names.

A finding blocks only when the reviewer demonstrates it. The demonstration is a failing input, a request that obtains what it is not permitted to obtain, a measured value above a budget, or a line of a repository standard. A finding that the reviewer cannot demonstrate in this way belongs to the list of improvements. A full audit is a separate activity, on request.

| Question | Topic | A finding blocks with |
|---|---|---|
| Security 1 | Who can call it? For each entry point or response shape that the change adds or modifies: what can the least trusted caller do or read? | A request by that caller and what it obtains, against a line of the specification or a repository standard |
| Security 2 | Which sibling paths bypass the guard that the change adds or modifies? | The path, and a request that passes it without the guard. If an approved decision leaves the path open, the reviewer names it and does not block |
| Security 3 | Does external input reach an interpreter: SQL, a header, HTML, a URL to fetch, a shell? | The value, and the line where it arrives unescaped |
| Security 4 | Can a secret or a personal field leave the system: to a log, an error tracker, a URL, a cache, an evidence file, another host? | The path from source to sink |
| Security 5 | Can unmerged code reach a deployment? This applies only to CI, runner, cache and deployment files | The job and the shared resource |
| Performance 1 | Does the specification name a budget for this path? If so, measure it | The measured value above the budget |
| Performance 2 | Is there a call per item: a query or a remote call inside a loop, or per request without a cache? | A repository standard that names the pattern, or the measurement of question 1 |
| Performance 3 | Is it bounded: a read, a list, an upload or a job without a limit, a page size or a timeout? | An input that the product permits and that gives a wrong result or exceeds a named limit |
| Performance 4 | Is there a network call inside a lock or a transaction, or a new lock order? | Two paths that take locks in opposite order, or a repository standard that forbids the call |

### Delivery

The agent delivers the change itself, with git and the client of the hosting platform.

| Attribute | Value |
|---|---|
| Purpose | Publish the change for review |
| Performed by | Agent |
| Inputs | The reviewed change and the summary |
| Outputs | One commit on the branch, and a merge request whose description is the summary |

Delivery has the following rules.

1. When the merge request opens, the branch must hold one commit for the change, with the reviewed title as its subject.
2. The count of verified criteria must be in the summary before the merge request opens. `crisol stage-done review` writes and replaces only that line, so a repeated call is safe. The total is the number of criteria on the specification page, plus each criterion with a number above the highest number of the page. The owner adds such a criterion after the approval, and the CLI reports one that has no decision of the owner on record after the approval. A criterion that the owner removed keeps its number and has the status "not checked", with a note. A criterion with no record also counts as "not checked". If the call fails, the agent writes the count, and the summary states that the count is the agent's own.
3. The description of the merge request is the complete summary file. The agent must pass the file and must not retype its text, so that the two cannot differ. Pictures are the one addition, as "Pictures and diagrams" describes.
4. The agent must open the merge request for review, and not as a draft. The run is complete when the merge request exists.
5. While its worktree exists, the same run handles review comments. The agent adds one commit and updates the summary. It calls `crisol stage-done review` again if a result changed, so that the count is current. It then passes the file again to the same merge request and attaches the pictures again. If the agent corrected the title, it sets the new title on the merge request. It must not open a second merge request.
6. When the merge request exists, the agent calls `crisol stage-done delivery`, and it calls it again after each update of the merge request. When telemetry is on, that call keeps a copy of the working files, as "Telemetry" describes.
7. When the run cannot push, the agent stops at the commit. It does not call `crisol stage-done delivery`, and it names the remaining steps to the owner.

## Escalation

After the approval, a run has no further planned stop. The agent continues without the owner. It escalates when, in its assessment, a matter requires a decision by the owner. The method names four such cases.

1. The matter is outside what was approved.
2. An acceptance criterion cannot be built as approved.
3. The environment, which worked at the start, stops working, so that nothing can be verified.
4. A step would destroy something that is hard to restore.

A matter is outside what was approved when it adds, changes or removes an acceptance criterion. It is also outside when it changes an answer that the owner gave in part 2 of the page. The same applies when it includes something that part 4, "Not in this change", excludes. An addition that serves an approved criterion and does none of these is inside. Every other addition is outside.

When the owner asks for an addition after the approval, the owner's words approve it. When the fingerprint is on record, the agent does not edit the specification page. The agent records a decision of the owner with `crisol record-decision --owner`, and the summary quotes the owner's words and names the change. The agent records the answer to an escalation in the same way.

A change to a minor decision of the agent that the page lists is not an escalation, and the summary names it. A minor side effect is not a reason to escalate either. The agent reports it in the summary. The agent makes every other decision itself, acts on it, and records it in the list of the agent's decisions.

## Specification page

The specification page has one function: to define and explain the change in a form that the owner wants to read. A reader who has seen one page knows where to look on the next, because every page has the same five parts, in the same order, with the same names.

| Part | Name | Content |
|---|---|---|
| 1 | What you get | One statement in very large type, with one drawn picture of the change. This part fills the first screen |
| 2 | What we agreed | The questions of the discussion with the owner's answers. After them, the agent's minor decisions, one line each |
| 3 | Acceptance criteria | The core criteria only, numbered. Each criterion is one sentence that is true or false, with the way in which it is demonstrated in the local environment. A criterion that cannot be demonstrated locally is marked "seen only in production" or "not checked, because". The approval covers it with the others |
| 4 | Not in this change | Only what the discussion excluded, each item with its reason in a few words |
| 5 | The run | The run configuration, at the end of the page, as a compact grid with the same fields on every page |

The run configuration has eleven fields.

| Field | Content |
|---|---|
| Run | The name of the run |
| Depth | Short or deep, with the reason in one line |
| Files | The number of files that the change modifies, and their location |
| Branch | The branch of the run and its base branch |
| Ready check | The result of the ready check |
| Environment | How the local environment starts, and what runs in it |
| Tests | The test command |
| Model | The model and the effort setting of the session |
| Working files | The directory of the working files |
| Estimate | The duration that the agent expects for the run |
| Method | The version of Crisol |

Verification demonstrates each acceptance criterion by its number, and the reviewer examines the change against the criteria. The summary lists each criterion with its number and counts them, for example "Verification: 5 of 6 acceptance criteria".

### Fixed and variable elements

The template fixes the five parts, their names and their order, the fields of the run configuration, and the typography: regular typefaces only, without italics. The agent selects the picture, the wording and the extent of each part. A small fix has the same five parts, each of them short.

The page must not contain a block of risks, a ranking by harm, or warning colours for decisions that were approved. A risk is raised and resolved in the discussion, so the page has nothing to warn about. The page must also not contain text that explains the page, or a request to approve.

A page must meet three tests. Within ten seconds and without scrolling, the reader knows what the change delivers. After the first screen, the reader wants to read on. The reader finds the acceptance criteria and the run configuration immediately.

The method provides one template and four completed examples: a small fix, a change with a screen, a change without a screen, and a large feature. The section "Examples" links to them.

### Length

A page has no word limit. Its length follows the change, and the five parts remain the same at every size. A larger change has the following rules.

1. Above approximately seven criteria, the agent arranges the criteria in named groups, with continuous numbering.
2. A criterion or an answer can carry a collapsed block of detail that opens on a click: an example with numbers, the exact messages, or a contract. The page reads completely when every block is collapsed.
3. The page can contain more than one picture when the change has a sequence of steps or a set of states.
4. The owner can ask for more detail at any time. Before the approval, the agent adds it to the page. After the approval, the addition is a change, and the summary names it.

Run depth and page length are independent. The depth determines whether the analyzer examines a plan before any code exists. The length follows the change.

### Repository settings

A repository can configure four aspects of its pages and of its summaries.

| Setting | Description |
|---|---|
| Colours | The shared style of the template contains no colour. Nine colour variables form a separate small block, per repository or per company, with values for the light and the dark scheme |
| Additional parts | A repository can require one or more additional parts on every page, for example "What changes in the system", with the data, the interfaces and the jobs. Additional parts precede "The run", and the five fixed parts keep their numbers |
| Language | The language of the page, of the summary and of the title |
| Summary template | A repository that has its own template for the description of a merge request keeps it. That template carries the count marker of the method, and the CLI writes the count of verified criteria on the line after the marker |

A repository can add a part. It must not remove one of the five parts, rename one or change their order.

## Summary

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

The summary has no title line. The title of the merge request follows the standard for titles, which "Repository standards" contains. When no criterion passed, part 1 states it first, after any warning block. The summary must not contain what the merge request already shows, such as the size of the diff or a list of files. It must not contain an account of how the work went, a number on which no reader acts, such as the duration of a stage, or a heading without content.

The following example shows a summary. Its content is invented.

```
## What changes

Bots can no longer create accounts through the e-mail sign-up form. A person now passes a bot check before the sign-up button works.

Look first at the sign-up form and at `api/signup/`.

## Why

In the first week of December, about 400 accounts a day came from scripts, and each one received the welcome coupon. The form had no check that a person was present.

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

### Rendering on GitLab and GitHub

The summary is one file that renders correctly on both platforms. It uses only the Markdown that the two have in common, and it follows these rules.

1. The name of each part is a heading of the second level. The file has no heading of the first level, because the platform shows the title above the description.
2. A paragraph is one line. A line break inside a paragraph renders differently on the two platforms.
3. A table has an empty line before it and no empty cell.
4. Long evidence, such as an output, goes in a collapsed block, with an empty line before and after its content.
5. A reference to a merge request, a pull request or a commit is a full URL. An issue of the same project can be closed with "Closes #" and its number.
6. No line starts with "/", because GitLab runs such a line as a quick action when the description is saved. A name or a number with one of the signs "@", "~", "%", "$", "!" or "&" in front appears only in a code span. A platform turns such text into a reference or a notification. The marker of a warning block is the one exception.
7. A warning block has the bare form `> [!WARNING]`. The summary uses it only for a change that breaks a client.

### Pictures and diagrams

A diagram is a Mermaid block, which both platforms render, and it is part of the summary file. A picture is not part of the file. When the change has a screen and a picture shows what text cannot, the agent attaches a screenshot with the client of the hosting platform. The client adds the picture after the text of the description. Each picture has alternative text, where the client supports it. The agent must not attach a picture that shows a secret or personal data. If an upload fails, the summary describes in words what the picture showed, and the run continues.

### Lessons and debts

Each lesson and each debt is one line with a fixed prefix, `- lesson:` or `- debt:`, in part 6 at the end of the summary file. These lines are part of the description of the merge request, so the person who reads it sees what the change leaves open. A debt must name a date.

The summaries of a repository reside in one directory. One search over them lists every open debt and every lesson that is not yet applied. A pass through the repository checklist performs that search. The run that resolves a line must change its prefix to `- done:`. Lessons and debts are stored in the summaries and in no other place.

Each lesson line must name the measure that prevents the mistake. The preferred measure is code or a script, then a check or a test, and last a text file. A lesson that recurs moves one level higher in that order.

## Writing skill

The method ships one writing skill. The agent applies it to every text that it writes for a person: the specification page, the summary, the title, and the run skill of a repository. The skill holds rules for plain words, for sentences and for structure, and a numbered list of the signs of machine-written text. The agent writes in the language that the repository sets, and a rule about an English word applies to English text only.

The writing skill is a copy of two public skills, one for technical writing and one for the signs of machine-written text. The copy carries the licence notice of its source, a reference to the source and its version, and the list of its edits. A later version of the source can then be compared with the copy.

## Working files

A run keeps its working files in one directory that git ignores, `.crisol/` at the root of its worktree. The directory contains the specification page, the plan, the state file and the evidence. It also contains the list of the agent's decisions, the title and the log of the calls of the CLI. The decisions of the owner are there too, such as an override or a decision after the approval. It belongs to the worktree, and it is deleted with the worktree.

The installation adds the ignore rule in two places. The first is `.gitignore`, which is versioned with the repository. The second is `.git/info/exclude` of the clone, which applies to every worktree of that clone.

The summary is the only file of its own that a run adds to the repository. Everything else that a run modifies is part of the change and is committed with it. This includes the code, the tests, and a fact that the run established for the run skill or for a layer document. A change to a layer updates the document of that layer in the same merge request.

In version 1.3.0, the summaries of a repository reside in `docs/changes/`, one file per run, with the date and the name of the run in its name. The page settings reside in `docs/crisol/`, and the standards of a repository in `docs/standards/`.

### Telemetry

Telemetry is an option that keeps the working files of a run after its worktree is removed. The records of earlier runs show how the method behaves, and without the option they are deleted with the worktree. Telemetry is off unless the environment variable `CRISOL_TELEMETRY_DIR` names a directory. The variable belongs to the shell in which the agent runs and not to the repository, so nothing in a repository states whether telemetry is on. The owner sets the variable only where the working files can be kept.

Telemetry has the following rules.

1. When the variable is set, `crisol stage-done delivery` copies the working directory of the run into that directory, under the name of the repository and of the run. A repeated call replaces the copy. The CLI makes the name of the repository safe for a path, and it refuses a target outside that directory. A relative path in the variable starts at the root of the main worktree of the clone. The name of that folder is the name of the repository.
2. `crisol telemetry-collect` copies the working directory of every worktree of a clone in the same way. The owner runs it for the runs that did not reach delivery, and no stage depends on it. When the variable is not set, the command copies nothing and states that.
3. The copy holds everything that the working files hold, including the evidence and the log of calls. It stays on the machine of the run, and the CLI sends nothing over a network.
4. If a copy fails, the CLI records the failure, and the run continues.

## The `crisol` CLI

The CLI is one script with no dependency of its own, and it resides inside the Crisol skill. The agent calls it at the steps that the text of the method names, always in the same form, from the root of the repository. Every command is safe to run twice, and no command waits for input. Each command prints one short line of result, and an error names the next call. The CLI keeps a log of its calls in the working directory.

The agent calls seven commands in a run. This document writes each call in the short form `crisol <command>`. The text of the skill gives the full command line from the root of the repository.

| Command | Function | If the command fails |
|---|---|---|
| `crisol start <name>` | Starts the record of the run and writes the state file. It records the version that the copy of the Crisol skill states, and it compares the files of the method with the checksums of that version. A second call reports the run that exists | The agent continues according to the text of the method and states this in the summary |
| `crisol stage-done <stage>` | Records that a stage is complete. For the approval, it takes the owner's words and records them with the time. It takes the fingerprint at the approval, or at the end of the specification when the approval came first. For the review, it writes the count of verified criteria into the summary. For the delivery, it keeps the telemetry copy | The agent continues according to the text of the method and states this in the summary. For the approval, the summary quotes the owner's words |
| `crisol status` | Prints the current stage and the next call | The agent reads the state file |
| `crisol test-fails <id> -- <command>` | Runs a test command and records the failing half of a pair. It rejects the record when the test passes | The agent runs the command directly and states this in the summary |
| `crisol test-passes <id> -- <command>` | Runs the test command and records the passing half of the pair. When the test fails, or when the command differs from the command of the failing half, it records that, and the pair has not passed | The agent runs the command directly and states this in the summary |
| `crisol record-result <kind> <id> <status> [<note>]`, or `crisol record-result check <id> -- <command>` | Records the result of a check or of an acceptance criterion as one line in the fixed form. The kind is `check` or `criterion`. The status is one of the four result statuses, and a note can name what is missing. For a check that has a command, the agent passes the command after `--` in place of the status. The CLI then runs the command and derives the status | The agent runs the command directly and states the result in the summary. A command that did not run has the status "could not run" |
| `crisol record-decision "<what>" "<why>"`, or `crisol record-decision --owner "<words>" "<what changes>"` | Adds one line to the list of the agent's decisions. With `--owner`, it adds the line to the decisions of the owner instead, with the owner's words | The agent writes the line into the list directly |

The stage of `crisol stage-done` is one of nine names: `ready-check`, `discussion`, `specification`, `approval`, `plan`, `implementation`, `verification`, `review` and `delivery`. The stages have this order. The CLI records a stage that comes out of order, with a note that names the missing stages. Enforced rule 1 still rejects a stage after the approval when no approval is on record. A short run has no call for `plan`, and in a small fix `approval` can come at any point after `ready-check`.

The CLI holds no command of a repository. The run skill names the commands for the health check, for the tests and for the build, and the agent passes each of them to `crisol record-result`. An eighth command, `crisol telemetry-collect`, is for the owner, and "Telemetry" describes it.

When `crisol start` finds a mismatch between the files of the method and their checksums, it records the mismatch. The summary names it, and the run continues.

The CLI has four exit codes. Code 0 means that the call is done, also when it recorded a failure or a "could not run" result, so the agent reads the message. Code 1 means that an enforced rule rejected the call. Code 2 means wrong use, and code 3 means that the CLI could not complete its own step.

A record of a test, or of a check that has a command, holds the command. When the CLI cannot read a line of the checksum list or of a record file, it skips the line, records that, and continues.

### Enforced rules

The CLI enforces two rules.

1. The agent must not implement without an approval on record. Without the approval and the specification on record, `crisol stage-done` rejects every later stage, and `crisol test-fails` and `crisol test-passes` reject every call. `crisol stage-done approval` rejects a call without the owner's words. Nothing else removes the block.
2. The record of a failing test must come from a test that fails. `crisol test-fails` rejects the record when the test passes. A record of "could not run" is not the failing half of a pair. If the rejection is wrong, the agent runs the test command directly, and the summary states the reason.

A rejection states what is missing and what to do next: obtain the approval in the conversation, or correct the test. In every other case, the CLI records what happened and the run continues.

An approval is on record when the record holds the owner's words and the fingerprint of the page. The CLI keeps the approvals in a file to which it only adds lines. A repeated `crisol stage-done approval` with the owner's words writes a line that is missing, and `crisol stage-done specification` takes a fingerprint that is missing. An empty page gets no fingerprint.

When the fingerprint is on record, `crisol status`, `crisol stage-done review` and `crisol stage-done delivery` compare the page with it. The CLI records and reports a page that changed, that is empty or that is missing, and it does not reject for that. `crisol record-result` can record a criterion with a number above the highest number of the page. When no decision of the owner is on record after the approval, the CLI then records and prints a note. The same three calls report it.

The ready check is the only check that stops a run. It applies at the start and once more before the specification, and the owner can override it.

A check that is added to the method records only. It becomes an enforced rule only in a later version, on the basis of what the summaries show.

### State file

The state file is the checklist of the run, and the CLI is its only writer. The agent calls `crisol stage-done` when a stage is complete, and a repeated call is safe. After its context is compacted, the agent must call `crisol status`, which prints the stage and the next call.

### Responsibilities outside the method

Crisol adds no hook, no lint or CI check, and no permission rule to a repository. The hosting platform and the review of the merge request protect a branch. The configuration of the repository and of the agent protects a machine.

## Repository requirements

The method separates what is common to all repositories from what a repository provides.

| Category | Content | Reason |
|---|---|---|
| Identical in every repository | The text of the method with the repository checklist, the text of the two review agents, the page template, the writing skill, the CLI | None of them depends on a fact of a repository |
| Obtained during the run, written nowhere | The structure of the code, its call relations, the history of a file, the risk of a change | The agent reads them when it requires them |
| Per repository, executed in every run | The run skill | A run executes it, so an outdated line becomes visible immediately |
| Per repository, read by the agents | The repository standards. The layer documents. The page settings | The agents apply them by judgement. No command executes them |

### Run skill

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
4. Every run executes the run skill. When a run establishes a fact, the agent must add it to the run skill in the same merge request, and the reviewer examines the addition.
5. If the run skill is wrong, the owner of the run can override the checks that depend on it.
6. A map of the features of the product, when a repository keeps one, is a set of separate files next to the run skill. It does not count toward the 150 lines.

A repository without a run skill can still run. The agent attempts to start the product and determines a health check itself, as it does in any project. If that check passes, the run continues, and the summary carries a debt line to write the run skill. If it fails, the run stops at the ready check.

The run skill names every command that a check of the method executes: the health check, the test command and the build command. The instruction file holds the commands for lint, for type checking and for a single test file, and states what not to modify. The agent supplies the command for a single test file when it calls `crisol test-fails`.

### Other skills in a run

A run can use another skill of the repository when that skill supports the work of a stage and does not do the work of Crisol itself. A skill that explains a subsystem is an example, and so is one that proves a single fact or that verifies in a browser.

The Crisol skill alone determines the stages, obtains the approval, commits and delivers.

### Repository standards

The repository standards are the reviewer's criteria. Crisol provides five standards as default texts. The comment standard and the standard for titles apply to every change. Three design standards apply when a change adds or modifies a table, a route or a module. A repository can make a default stricter or less strict, and the file of the repository then applies. The people who maintain a repository decide whether it adopts the default for comments and for titles or keeps its own rule.

Each standard is a short list of numbered lines. It can have a test line, which states how the reviewer checks, and it ends with a weight line. The weight line names the breaches that block, or the lines that do not block, and every breach that it does not name takes the other weight. In some standards a failed test also blocks. A blocking breach is a blocking finding. Every other breach goes to the list of improvements, which does not prevent delivery.

#### Comments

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

#### Titles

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

#### Design standards

Three default standards apply to the design of code that a change adds or modifies. Each has the form of the title standard: numbered lines, one test for the reviewer, and a weight line. Each is a file of its own.

| Standard | Applies when the change adds or modifies | Test of the reviewer |
|---|---|---|
| [SQL tables and migrations](../../skills/crisol/references/standard-sql-tables.md) | A table, a column, a constraint, an index or a migration | Read the migration as if the previous release still runs and the largest table it touches holds ten million rows. It fails if a query of the previous release would error, or if a statement blocks writes while it scans or rewrites that table. |
| [HTTP API](../../skills/crisol/references/standard-http-api.md) | A route or its handler | For each route that the change adds or modifies, read only its method and path. A reader who knows HTTP predicts what it does, whether a retry is safe, and what a client receives on failure. The route fails if a prediction is wrong. |
| [Layering](../../skills/crisol/references/standard-layering.md) | A file of the core, a port or an adapter | List the imports of each core file that the change adds or edits. Each import must resolve to the core, the standard library, or the allow-list of the repository. |

The design standards have the following rules.

1. For each design topic that it has, a repository has one written rule: its own, or the default. An agent therefore does not invent a convention when it creates a table, a route or a module.
2. A rule that a repository has in writing, or that its code already follows, takes precedence over the default. The repository's file for the topic records that rule, and existing code is not changed to fit a default.
3. Where the code holds two rules on one point, the written rule states which one applies to new code. Old code changes only when a change touches it.
4. A topic that a repository does not have needs no rule. A repository without SQL tables has no standard for tables. A simple wrapper around a database needs no layering standard, and a service with few outside dependencies adopts its smallest form.
5. The agent reads the standard of a topic before it writes code on that topic. The reviewer applies the standard only to what the change adds or modifies, and reports each finding with the line number of the standard. The weight line of the standard determines what blocks.
6. Each default leaves some points to the repository, for example the version scheme of an API. The repository's file for the topic, a copy of the default or its own rule, records the decision on each of them.

### Repository checklist

The preparation of a repository is not part of the method. It is separate work before the first run, and it differs per repository. The method provides the checklist of what a repository contains, so that a run is effective.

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
4. The installation of the method is manual. A person or an agent copies the files of the version into the repository, the same copy in every repository, and adds the two ignore rules. Each place gets a real copy and not a symbolic link, because Git can check out a link as a plain text file on Windows. The folder for skills and for agent files differs per agent product, and each version of the method sets it in its installation instructions.

## Authoring rules for the method text

This section addresses the people who write and maintain the Crisol skill. The text of the method is one skill: an entry file and reference files. The entry file holds the stages in their order, the rules of every run and the known pitfalls, with the most important instructions first. It has fewer than 500 lines and fewer than 5,000 tokens, because at least one agent product keeps only that much of a skill after the context is compacted.

The description of the skill states what the skill does and when it applies. It also states that an agent starts a run itself for any change that it is given, and that the request does not approve the specification.

A reference file holds what one stage requires: the page template, the summary template, a standard, or the questions of the reviewer. The entry file names each reference file together with the moment at which the agent reads it. A reference file does not refer to another reference file.

A review agent does not see the skill. Its agent file and each brief therefore name, by a path that the installation sets, one file with the rules that both review agents share. The method calls another skill by its name, or by its path when only a person can start that skill. It does not repeat the text of that skill.

The text of the method names no agent product. The installation instructions of a version name the folder of each product. The CLI holds the same folders as a map, so that `crisol start` can check every installed copy. The instruction file is `AGENTS.md`, and a skill follows the open standard for agent skills.

The two review agents are agent files without an edit tool. Their text is written once. The format of an agent file differs per agent product. Each product in use gets the text in its own format, with the settings that remove its edit tools and that grant a shell where the product allows one.

Three rules take precedence over the others.

1. Where a rule would replace the agent's assessment, state the goal and leave the decision to the agent. The run depth, the need to ask and the form of a page are decisions of the agent, each with a stated reason.
2. State the instruction and not the command. The text says "have a review agent with a fresh context review the change" and "start the product and demonstrate each criterion". It names no command of the agent product, because the agent determines the command itself. The same text can then be used in more than one product.
3. Request visual quality in concrete terms. The page template describes a good page, and the agent inspects its rendered page.

Twelve rules apply to every line of the text.

1. Write each rule once, as a plain sentence, without bold type or capitals.
2. State the reason next to the rule. If no one can state a reason, delete the rule.
3. Replace "never" and "always" with the scope and the exception.
4. State what to do, and not what to avoid.
5. Write only what the model cannot find in the repository.
6. Give one default, and not a list of options.
7. Fix an order only where a wrong order breaks a later step.
8. Put a rule that must hold in every run into code, and keep that set small.
9. Set how thoroughly an agent reasons with the effort setting, and not with words. Every agent of a run uses the model and the effort setting of the session.
10. For the output that the agent writes, show one concrete example. Do not set word or line limits for it.
11. Write for a reader who has seen none of the work, with the outcome first.
12. Test each change of the text with and without the change, on every model in use.

At the step where each occurs, the text must name the call of the CLI, with its full command line. It must also name the decisions that the agent made without the owner and the measure for each lesson, so that the agent writes them. The text must also contain two short lines. One states how much testing a run requires. The other states that the key rules reside in the repository's instruction file for agents, and that no other agent relays them.

## Examples

The method provides four specification pages with the template. A fifth page shows the second example in other colours. The content of every example is invented.

| Example | File |
|---|---|
| Specification page of a small fix | [spec-small-fix.html](../../skills/crisol/assets/examples/spec-small-fix.html) |
| Specification page of a change with a screen | [spec-with-screen.html](../../skills/crisol/assets/examples/spec-with-screen.html) |
| Specification page of a change without a screen | [spec-no-screen.html](../../skills/crisol/assets/examples/spec-no-screen.html) |
| Specification page of a large feature | [spec-large-feature.html](../../skills/crisol/assets/examples/spec-large-feature.html) |
| The second example in other colours | [spec-other-colours.html](../examples/spec-other-colours.html) |
