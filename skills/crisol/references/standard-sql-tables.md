# Crisol 1.2.0: default standard for SQL tables and migrations

This file holds one default standard of Crisol 1.2.0. The Crisol method states when a default applies and how a repository replaces it. This is the first version of the standard.

## Scope

The standard applies to a repository that owns tables in a relational database. It applies to each table, column, constraint, index and migration that a change adds or modifies. Lines 2, 5 and 11 give the forms of PostgreSQL only. The forms of other database products are not part of this version. A repository with a document store has no standard for tables.

## Standard

The standard has the following text.

```
SQL tables and migrations
1. Names are lowercase letters, digits and underscores, with no quotes, no
   reserved word and no type prefix such as tbl_. A schema uses one form,
   singular or plural, for table names. A referencing column is
   <referenced table, singular>_id.
2. Every table has a primary key. A new key is a surrogate key of the type
   that the repository chose (default: 64-bit identity; PostgreSQL: not
   serial). A natural key that the domain makes unique gets a UNIQUE constraint.
3. Every reference to a row of another table is a FOREIGN KEY with an
   ON DELETE action chosen for that relationship, and an index that starts
   with the referencing columns.
4. A column is NOT NULL unless the change can state what null means. A
   DEFAULT exists only where one value is right for every row that omits it.
5. Types: a point in time is an absolute instant (PostgreSQL timestamptz).
   Money and other exact quantities are an exact decimal or integer minor
   units, never a float or a money type, with the currency in a column when
   more than one currency is possible. A length or format limit on text is a
   constraint chosen on purpose (PostgreSQL: text with CHECK, not char(n)).
6. A closed set of values is a CHECK constraint when the set is fixed, or a
   lookup table with a foreign key when it can change. Not a native ENUM type.
7. Ranges, formats and uniqueness that the data must obey are constraints in
   the database. CHECK constraints and indexes have names in one pattern.
8. No list of values in one column, no reference whose target table is named
   in a type column, no entity-attribute-value table, no single-table or
   product table inheritance. Many-to-many is a junction table with two
   foreign keys and a key over the pair. Subtypes are their own tables.
9. A JSON column holds a document that is read and written whole, in the
   binary JSON type where there is one, with a size limit. A field that a
   query filters, joins or constrains is a column.
10. A migration works while the previous release runs. Renaming, dropping or
    changing the type of a column in use takes separate deploys: add, write
    both, backfill, move reads, stop writes, drop.
11. On a table that already holds data, a migration sets a short lock
    timeout, builds indexes without blocking writes (PostgreSQL: CONCURRENTLY,
    outside a transaction), adds a foreign key or CHECK unvalidated and
    validates it in a later step (PostgreSQL: NOT VALID), and backfills in
    batches outside the schema transaction.
12. Every schema change is a new migration file of the repository's tool,
    with a down step or a stated reason why it cannot be reversed.
Test: read the migration as if the previous release still runs and the
largest table it touches holds ten million rows. It fails if a query of the
previous release would error, or if a statement blocks writes while it scans
or rewrites that table.
Weight: a breach of lines 2, 3, 5, 8, 10, 11 or 12 blocks, and so does a
migration that fails the test. A breach of only lines 1, 4, 6, 7 or 9 goes
to the list of improvements.
```

The weight follows the cost of a later correction. A missing key, a wrong type for time or money, a polymorphic reference, or a lock on a large table costs a data migration or an outage. A name or a missing check constraint costs one small change.

## Decisions of the repository

The standard leaves the following points to the repository. The repository's file for the topic records the decision on each of them:

- the database product and its minimum version;
- singular or plural table names;
- the type of the key and the name of the key column;
- soft or hard deletion, retention and history tables;
- audit columns beyond the time of creation and of update;
- the naming pattern of constraints and indexes;
- the form of a closed set of values, where line 6 allows more than one form;
- money as a decimal or as integer minor units;
- the migration tool, whether migrations run before or after a deploy, and the time limit of a migration;
- tenancy columns, schemas per module, partitioning, collation and case-insensitive text;
- the action on delete of each relationship, which line 3 only requires to be chosen.

## Existing rules

The person or the agent that prepares a repository looks for the rule that it already follows. The signals are listed with the strongest first.

1. A written rule: a section on the database in the instruction file or in the documents, or a decision record on the design of the schema.
2. A linter for SQL or for migrations, in its configuration or in CI.
3. Helpers in the migration code that enforce a rule, for example for an index that does not block writes.
4. A consistent schema. A script counts, from the schema or from the migrations, how many tables follow each pattern. The patterns are the form of names, the type and name of the key, the reference columns, the type for time, and the names of constraints. A pattern that nine tables in ten follow is a rule, even if nobody wrote it.

With signal 1 or 2, the repository keeps its rule, and the default supplies only the lines that the rule does not cover. With signal 4 alone, the repository's file records the observed rule. A person who maintains the repository confirms it. The default supplies the points on which the schema has no pattern. With no signal and fewer than about ten tables, the repository adopts the default. With no signal and ten tables or more, the schema holds mixed patterns, and rule 3 of the design standards applies.

The thresholds of this section and of the test are estimates. They are not tested on a repository.
