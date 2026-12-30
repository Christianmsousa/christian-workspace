---
description: Layer order for implementing one back-end task, plus the back-end checks of each wave. Used inside implement-feature for an approved plan.
---

# Workflow: implement-back

Waves, dispatch, review and status follow [`implement-feature`](../shared/implement-feature.md). This file adds what is specific to the back-end.

Agents: [`implementer-back`](../../agents/back/implementer-back.md) for code, [`test-engineer-back`](../../agents/back/test-engineer-back.md) for tests.

## Gate

A change of more than two files, a new contract, a schema change or an integration needs an approved plan. A smaller task with no design decision is done directly, without this workflow.

## Brief of each task

```text
Task: <from the plan>
Files you own: <paths>
Reference pattern: <paths>
Expected change: <what>
Done when: <criterion>
Layer order: this file
```

## Layer order inside a task

Follow only the steps the task covers. Each step ends before the next starts, so the compiler checks it.

| # | Step | Done when |
|---|------|-----------|
| 1 | **Migration**, per the policy in `AGENTS.md`: skill [`new-migration`](../../skills/back/new-migration/SKILL.md) | runs on the real engine |
| 2 | **Persistence entity** and mapping to and from the domain | every column mapped; generated query types refreshed |
| 3 | **Domain:** behavior and invariants, no persistence or transport types | rules are methods on the object |
| 4 | **Data gateway:** interface, then implementation | every query filters by tenant |
| 5 | **Service or use case**; other modules only through their internal gateway | transaction boundary is explicit |
| 6 | **Operation objects and result models** | suffixes match the folder |
| 7 | **Payloads, controller, API description:** skill [`new-endpoint`](../../skills/back/new-endpoint/SKILL.md) | permission declared, collection updated |
| 8 | **Tests**, including error and permission paths | pass |

Cross-cutting, inside the step where they happen: timeline writes ([`history-timeline`](../../references/back/history-timeline.md)), external calls ([`new-feign-integration`](../../skills/back/new-feign-integration/SKILL.md)), status flows ([`state-flows`](../../references/back/state-flows.md)).

Placement: [`layers`](../../references/back/layers.md).

## Waves, review and closing

Follow [`implement-feature`](../shared/implement-feature.md#per-wave). The back-end differences:

- The check of each wave is the build and the architecture tests.
- The review by the [`code-reviewer`](../../agents/shared/code-reviewer.md) also covers the areas of skill [`review-architecture`](../../skills/back/review-architecture/SKILL.md), and blocks a new migration where the policy says edit, or an edited one where it says add.
- [At the end](../shared/implement-feature.md#at-the-end): if a contract changed, [`frontend-integration`](../../agents/back/frontend-integration.md) builds the contract package.
