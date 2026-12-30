---
name: new-migration
description: Use when asked to create a database migration, add a column, create a table or otherwise change the schema. Checks versions and branch conflicts, writes the SQL and updates what maps it.
---

# New migration

## 1. Policy

Read `AGENTS.md`: edit the existing migration (only while no environment keeps data) or never edit a merged one. Without a declaration, never edit. Design doubts first go through [`database-review`](../database-review/SKILL.md).

## 2. Check state (read-only)

Flyway-style example; adapt the path and tool to the project.

```bash
ls src/main/resources/db/migration/ | sort -V
git log --oneline --all -- src/main/resources/db/migration/
git branch -a
git ls-tree --name-only <branch> src/main/resources/db/migration/
```

Never trust a version number written in a document. Report:

```text
Latest migration: <file>
Next available: <version>
Gaps: <list or none>
Branch conflicts: <list or none>
```

A conflict or an unexplained gap: stop and tell the user.

## 3. Choose the file

| Case | File |
|------|------|
| Policy allows editing and the table's migration exists | edit it in place |
| Otherwise | next version, the project's pattern, e.g. `V42__add_order_note.sql` |

One feature's statements go in one file.

## 4. Write

Copy the most recent migration's types, names and indexes. Rules and templates: [`data-and-history`](../../../references/back/data-and-history.md); history tables: [`history-timeline`](../../../references/back/history-timeline.md).

```sql
ALTER TABLE orders ADD COLUMN note VARCHAR(500);

ALTER TABLE orders ADD COLUMN channel VARCHAR(20) NOT NULL DEFAULT 'STORE';

CREATE INDEX idx_orders_company_channel ON orders (company_id, channel);
```

When data is kept, `NOT NULL` without a default fails on existing rows: follow the staged steps in the reference.

## 5. Update what maps it

1. Persistence entity.
2. Domain class.
3. Conversions in both directions.
4. Generated query types.
5. Test fixtures and seeds.

## 6. Validate

Run on the real database engine, local or test. A suite that generates the schema from entities does not validate SQL. Editing an applied migration requires resetting that database: it is destructive, so confirm the target and ask first.

## Output

```text
File: <path> (new | edited)
Changes: <tables and columns>
Code updated: <files>
Validated on: <engine, how> | not validated (<why>)
```
