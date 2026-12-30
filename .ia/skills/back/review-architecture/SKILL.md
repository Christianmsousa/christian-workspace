---
name: review-architecture
description: Use to audit a back-end module for layer violations, module boundaries, payload rules and unprotected endpoints. Read-only, reports findings with file, line and fix.
---

# Architecture review

Scope: the module or area the user names; if none, ask which.

## 1. Run

The project's architecture tests, if any. Report failures first.

## 2. Search

Starting points for Java and Spring; adapt names to the project. A hit is a lead: open the file before reporting.

```bash
M=src/main/java/<base>/<module>

rg -n 'PersistenceGateway|Repository' $M/entrypoint/controller $M/entrypoint/gateway/internal/impl
rg -n '^import .*\.(dataprovider|core)\.' $M | rg -v '<base>\.<module>\.|<base>\.common\.'
rg -n '@(Get|Post|Put|Patch|Delete)Mapping' $M/entrypoint/controller
rg -n 'new (IllegalArgumentException|IllegalStateException|RuntimeException)\(' $M
rg -n 'catch \([A-Za-z]*Exception ignored' $M
rg -n '@Scheduled' $M | rg -v 'entrypoint/job'
rg -n 'FetchType.EAGER' $M
```

For each mapping found, confirm a permission declaration on the method or a listed public route.

## 3. Read and check

| Area | Violations | Reference |
|------|------------|-----------|
| Layers | controller or internal gateway reaching data access; rules, queries or transactions in `entrypoint`; use case that only forwards | [`layers`](../../../references/back/layers.md) |
| Boundaries | importing another module's internals; domain enum crossing modules; foreign key across modules | [`layers`](../../../references/back/layers.md) |
| Contract | shared payloads; entity as response; second page envelope; casing broken | [`api-contract`](../../../references/back/api-contract.md) |
| Access | no declared requirement; inline permission logic; missing tenant or object check | [`authorization-and-errors`](../../../references/back/authorization-and-errors.md) |
| Errors | generic exceptions; swallowed errors; no handler | same |
| Data | history overwritten; mutable balance | [`data-and-history`](../../../references/back/data-and-history.md) |
| Partners | rules in the client or gateway; secrets or bodies logged | [`new-feign-integration`](../new-feign-integration/SKILL.md) |
| Project | the build-breaking rules in `AGENTS.md`; the language rules in `stacks/` | |

## Severity

- **Blocking:** data leak or unauthorized access, lost history, broken architecture rule.
- **Should fix:** contract or convention broken.
- **Suggestion:** naming, missing error test.

## Output

```text
[BLOCKING] <file>:<line>
Problem: <what>
Fix: <how>
```

End with what was run and what was only read. If clean, say so.
