---
name: database-review
description: Use before writing a migration, when an entity or table is created or changed, or when a modeling choice is in doubt. Audits the design and does not write SQL.
---

# Database design review

Guides and records the decision; the user decides. Does not generate the migration, tune existing queries or choose code layers. Invents no rule without a basis in the code or a decision record.

## Before

1. Read the plan or spec.
2. Read existing decision records; reference them instead of reopening.
3. Read the module's entities and migrations, and one comparable table.

Answer each item as **ok**, **problem** or **question**. Questions are areas with no single pattern: answer them in the spec, with a recommendation. Guide: [`data-and-history`](../../../references/back/data-and-history.md).

## Checklist

**1. Identifiers**
- [ ] Same generation and type as existing tables

**2. Tenancy and scope**
- [ ] Tenant key present and not null
- [ ] Narrower scope (branch, warehouse): needed? nullable or required? what does null mean?

**3. Aggregate and ownership**
- [ ] Which is the root and does it control the children's invariants
- [ ] Can a child exist without the parent; what deleting the root does

**4. Relationships and references**
- [ ] Lazy loading; cascade only for composition
- [ ] Foreign keys only inside the module; composite with tenant where the parent allows

**5. Integrity**
- [ ] Nullability matches meaning
- [ ] Each uniqueness invariant is a constraint, partial when rows are soft-deleted

**6. Auditing and removal**
- [ ] Creation and update instants; if skipped, why
- [ ] Deletion instant, status or boolean, consistent with the module

**7. History**
- [ ] Must past values be kept: validity period, ledger, snapshot or [timeline](../../../references/back/history-timeline.md)
- [ ] Do relationships need to filter current records

**8. Types**
- [ ] Money exact, with one representation per meaning
- [ ] Instants with time zone; structured columns have a typed shape

**9. Indexes**
- [ ] Each listing filter and sort covered
- [ ] Foreign keys covered
- [ ] Recurring condition: partial index
- [ ] No index without a query

**10. Access**
- [ ] Fields visible only with a permission
- [ ] Read and write permissions differ
- [ ] Scope reflected in queries

**11. Rollout**
- [ ] Migration policy followed
- [ ] Effect on existing rows and on the running version
- [ ] Lock or backfill cost on large tables

## Decision record

Write one only when the decision contradicts or sets a pattern, spans modules, has a trade-off a reasonable developer would question, or reverses behavior already released. Not when it follows the module's pattern or the reason is evident in code. Ask before writing it.

## Inspecting a local database

Read-only user only; queries in [`data-and-history`](../../../references/back/data-and-history.md#inspecting-a-database). No writes, DDL or grants without explicit approval.

## Output

```text
Blocking: <item, table, problem, fix>
Questions: <question, options, recommendation>
Ok: <item numbers>
Decision records suggested: <list or none>
```
