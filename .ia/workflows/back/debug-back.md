---
description: Reproduce, isolate and fix a back-end bug at the correct layer, then verify and report.
---

# Workflow: debug-back

Back-end detail for [`debug`](../shared/debug.md). Input: the problem description.

## 1. Reproduce

Before touching code, confirm the problem and its scope: the failing endpoint, method or test. Reproduce with an existing test, a new failing test or a request from the collection, and record the exact output. If you cannot reproduce, stop and say what you tried and what you need.

## 2. Confirm it is a bug

Find the rule in the code and in the tests that assert it (effective price, balance, permission). Docs are only a hint. A surprising behavior asserted by a test may be intended: ask.

## 3. Isolate

Trace controller to service or use case to gateway to SQL.

| Symptom | Look first |
|---------|------------|
| Invalid data accepted, or 500 for bad input | request validation |
| Wrong result with right data | service, use case, domain method |
| Missing or extra rows, wrong order, repeated page | gateway query, filters, sort key |
| Data of another tenant or unit | tenant and scope filters, object check |
| Allowed user denied, or the reverse | declared permission, authorization component |
| Works in tests, fails in production | schema versus entity, migration, database dialect |
| Duplicated effect | idempotency, retry, event replay |
| Lost update | missing version check or lock |
| Stuck in a status | pending events, failed step without recovery, unknown partner result |
| Lazy loading or slow listing | relationship loading, N+1, missing index |

For an authorization bug, find the nearest flow that already does the same check and fix at that layer, never inline in the controller.

State which hypotheses were ruled out and why.

## 4. Assess

| Type | Criteria | Action |
|------|----------|--------|
| Simple | one cause, one layer, no effect on other flows | fix |
| Complex | several layers, history or stored data affected, schema or contract change | [`plan-feature`](../shared/plan-feature.md) with root cause and impact; wait |

Data already written wrong is a separate decision: report how many records and how to tell them apart. Never repair data without approval.

## 5. Fix

The minimum fix, at the layer of the cause. No refactoring around it. Do not bypass architecture tests. Schema change: [`new-migration`](../../skills/back/new-migration/SKILL.md).

## 6. Verify

1. The reproducing test now passes.
2. Add a regression test if step 1 did not leave one, named condition and outcome.
3. Architecture tests.
4. The module's tests, or the full suite when more than one module changed.

## Report

```text
Root cause: <objective description>
Layer: <controller | service | gateway | entity | migration | integration>
Fix: <what changed>
Regression test: <class and method>
Affected data: <none | what and how many>
Ruled out: <hypotheses>
```
