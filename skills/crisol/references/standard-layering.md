# Crisol 1.0.0: default standard for layering

This file holds one default standard of Crisol 1.0.0. The Crisol method states when a default applies and how a repository replaces it. This is the first version of the standard.

## Scope

The standard applies to a service that has business rules and outside dependencies, for example a database, an external service or a queue. It applies to each file of the core, each port and each adapter that a change adds or modifies.

The standard does not fit every repository. A simple wrapper around a database, a script, a prototype and a client with a user interface only do not need it. A service with few outside dependencies adopts the smallest form: lines 2, 3, 6 and 9. That form keeps the main benefit, which is that the business rules run and are tested without the database, the network or the user interface.

## Standard

The standard has the following text.

```
Layering (ports and adapters)
1. The code has a core and adapters. The core holds the business rules. An adapter
   holds the code for one outside technology: a protocol, a store, a service or a tool.
2. A file of the core imports only the core, the standard library and the stable
   libraries that the repository allows. It never imports an adapter, a web or UI
   framework, a database driver or ORM, a queue or HTTP client, a vendor SDK, or config.
3. The core owns each driven port: its name and shape come from what the core needs,
   not from what the technology offers. A driven adapter implements it.
4. A driving adapter (handler, command line, consumer, job) checks the form of the
   input, calls the core, and maps the result to its protocol. It holds no business rule.
5. A driven adapter translates between the port and the technology and holds no
   business rule.
6. No framework or wire type enters a signature of the core: no request, response,
   ORM row, SDK object or generated transport type. The adapter maps it.
7. The core reports failure in its own terms, as domain errors or result values.
   It never returns or raises a protocol status. Each driving adapter maps them in one place.
8. A use case is the unit of atomic change. It commits or rolls back through a port.
   No adapter commits on its own, and the core never opens a connection.
9. One composition root per process creates the adapters and connects them to the
   ports. No other production file creates a driven adapter.
10. An adapter never imports another adapter.
11. A port with one implementation exists only to invert a dependency of the core.
    No interface is added inside the core or inside an adapter "for later".
12. Business rules are tested in the core with in-memory fakes of the ports. Each
    adapter has an integration test against the real technology or a local stand-in.
Test: list the imports of each core file that the change adds or edits. Each import
must resolve to the core, the standard library, or the allow-list of the repository.
Weight: a breach of lines 2, 6, 7, 9 or 10 blocks. A breach of only lines 1, 3, 4, 5,
8, 11 or 12 goes to the list of improvements.
```

The blocking lines are those that a reviewer can prove from imports and signatures. Lines 4, 5 and 8 require a judgement of what a business rule is, so a breach of them does not block. The sources do not agree on line 7, and line 8 rests on one source.

## Decisions of the repository

The standard leaves the following points to the repository. The repository's file for the topic records the decision on each of them:

- the names of folders and modules;
- the number of rings inside the core, and whether a separate layer of use cases exists;
- the mapping strategy, and whether the persistence model is separate from the domain model;
- the list of libraries that the core can import, which line 2 names;
- the style of errors, as exceptions or as result values;
- the test doubles, as fakes or as mocks;
- the wiring, by hand or with a container, and the location of an interface file;
- the tool that enforces lines 2 and 10, and whether it runs in CI.

A repository that adopts the smallest form states in its file that the other lines do not apply.

## Existing rules

The person or the agent that prepares a repository looks for the rule that it already follows. The signals are listed with the strongest first, and their order is an estimate.

1. An architecture check: a test or a lint contract that restricts imports between layers. A check is a rule that the repository has already chosen.
2. A build that separates modules with references in one direction only.
3. A written rule: a section on the architecture in the instruction file, or a decision record on the structure.
4. An import graph that keeps a direction. A script counts, for the inner folders, the share of imports that point outward. A share near zero in a codebase of some size is a working layering, even without a tool.
5. Folder names alone, for example `domain`, `core`, `ports` or `adapters`. They are a weak signal, and signal 4 must confirm them.

The person or the agent that prepares the repository treats the result as follows.

- Another sound layering, for example vertical slices or the structure of a framework used as intended: the default does not apply. The repository's file records its own rule as its standard. If the rule has no check, that person or agent proposes one.
- An intended layering with breaches: a report names the count and the worst files, and no code is moved. Rule 2 of the design standards applies, unless the people who maintain the repository choose the default.
- No layering, and a service with business rules: the repository adopts the default, or its smallest form.
