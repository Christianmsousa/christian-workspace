# Memory

Validated facts that cannot be derived from the repository and that help in a future task. It is not a log or documentation. The lifecycle is run by [`memory-promotion`](../workflows/shared/memory-promotion.md).

| Folder | Holds | In git |
|--------|-------|--------|
| `user/` | how to calibrate answers: role, preferences | yes |
| `feedback/` | confirmed corrections and successes, with the reason | yes |
| `decisions/` | decisions that have no official home yet | yes |
| `active/` | notes and candidates of the current task | no |

One fact per file, in kebab-case. [`INDEX.md`](INDEX.md) has one line per entry: link and summary.

## Entry format

```markdown
---
name: short-slug
description: one line used to decide whether to open the entry
type: feedback
verified: 2026-01-15
expires: 2026-06-30   # optional
---

The fact or rule, in one or two sentences.

**Why:** what happened that makes it matter.

**How to apply:** when it applies and what to do then.
```

`user` entries may omit why and how to apply.

## What goes in

| Keep | Discard |
|------|---------|
| A correction the user gave twice | what code, tests or docs already show |
| A non-obvious approach confirmed as right | counters, versions, folder layouts |
| A constraint that comes from outside the repository | progress and session history |
| A decision waiting for its ADR or doc | anything with a canonical home (link it) |

## Rules

- Never store secrets or personal data beyond the working profile.
- `user` and `feedback` are written only with the user's approval.
- An entry is a claim from a past date: check it against the code before acting on it.
- Re-validate entries older than 90 days; delete what stopped being true.
- A decision that gets documented leaves memory.
- Before publishing the repository, review `user/` and `feedback/`.
