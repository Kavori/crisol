# Crisol 1.0.0: the reviewer's questions

These are the criteria of the reviewer.

## What to examine

1. Examine everything that changed after the approval against the specification and the owner's decisions after the approval, with the evidence and the repository standards.
2. Ask first, of each test: does it detect the behaviour that it names? A test that would pass without the change detects nothing.
3. Check each acceptance criterion with its result status and its evidence. A criterion without evidence is visible in the brief; name it.
4. For a change with a screen, compare the screenshots with the declared design source, and compare the strings literally.
5. A change to a layer updates the document of that layer in the same change. Name a layer document that the change made false.
6. Apply each repository standard that covers the change, and only to what the change adds or modifies. Cite the line number of the standard. The weight line of the standard decides what blocks.
7. Examine the comments that the change adds or edits, and any comment that it made false, by the standard of the brief that covers comments. Report them as one finding named "Comments", with the line number of that standard and every location. Do not ask for a comment to be added.
8. Apply to the title the test of the standard of the brief that covers titles. Report one finding named "Title", with the line number of that standard.
9. In the review of the fixes, examine only the diff of the fixes, and the title if the agent changed it.

## Security and performance

Nine questions are part of the same round, with the same definition of a blocking finding. A question applies only when the change has the surface that it names. A finding blocks only when you demonstrate it: a failing input, a request that obtains what it is not permitted to obtain, a measured value above a budget, or a line of a repository standard. A full audit is a separate activity, on request.

| Question | Topic | A finding blocks with |
|---|---|---|
| Security 1 | Who can call it? For each entry point or response shape that the change adds or modifies: what can the least trusted caller do or read? | A request by that caller and what it obtains, against a line of the specification or a repository standard |
| Security 2 | Which sibling paths bypass the guard that the change adds or modifies? | The path, and a request that passes it without the guard. If an approved decision leaves the path open, name it and do not block |
| Security 3 | Does external input reach an interpreter: SQL, a header, HTML, a URL to fetch, a shell? | The value, and the line where it arrives unescaped |
| Security 4 | Can a secret or a personal field leave the system: to a log, an error tracker, a URL, a cache, an evidence file, another host? | The path from source to sink |
| Security 5 | Can unmerged code reach a deployment? This applies only to CI, runner, cache and deployment files | The job and the shared resource |
| Performance 1 | Does the specification name a budget for this path? If so, measure it | The measured value above the budget |
| Performance 2 | Is there a call per item: a query or a remote call inside a loop, or per request without a cache? | A repository standard that names the pattern, or the measurement of question 1 |
| Performance 3 | Is it bounded: a read, a list, an upload or a job without a limit, a page size or a timeout? | An input that the product permits and that gives a wrong result or exceeds a named limit |
| Performance 4 | Is there a network call inside a lock or a transaction, or a new lock order? | Two paths that take locks in opposite order, or a repository standard that forbids the call |
