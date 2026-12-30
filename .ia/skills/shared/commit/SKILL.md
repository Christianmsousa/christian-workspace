---
name: commit
description: Use when the user asks to create a branch, commit, or name a commit or pull request title. Conventional Commits with the Jira task key.
---

# Commit

Base: [Conventional Commits](https://www.conventionalcommits.org/). Commit and push only when asked.

**Short commits: one line, in English, no body.** The long explanation goes in the pull request, not in the commit.

## Steps

1. `git status` and `git diff`: stage only the files of this change.
2. Take the Jira key from the request or the branch name.
3. Write the title as below, commit, and show the hash and title.

## Branch

```text
type/KEY-NUMBER-what_it_does
```

```text
feat/CAEXA-2020-integrate_with_payment
fix/CAEXA-2031-block_cancel_after_shipment
hotfix/CAEXA-2040-restore_payment_webhook
chore/update_dependencies
```

- `type` is the same as the commit type; `hotfix` for an urgent fix straight to production (its commit is `fix`).
- The Jira key and number, then `-`.
- The description in English, lowercase, words joined by `_`.
- Without a task, leave the key out; never invent one.
- Create it from `main`, or from the release when the work is shared: skill [`release`](../release/SKILL.md). Never work directly on `main`.

The Jira key in the branch name is the one that goes in the commit title: `[CAEXA-2020] feat(payments): integrate with payment`.

## Title

```text
[TASK-123] type(scope): short description
```

| Part | Rule |
|---|---|
| `[TASK-123]` | the Jira key, taken from the request or the branch name. Without a task, leave it out; never invent one |
| `type` | one of the table below |
| `scope` | optional: the module changed |
| description | what changes, in English, a few words, up to 50 characters, imperative verb, no final period |

| Type | For |
|---|---|
| `feat` | new behavior |
| `fix` | a defect |
| `refactor` | same behavior, better code |
| `perf` | faster or lighter |
| `test` | tests only |
| `docs` | documentation only |
| `style` | formatting only |
| `build`, `ci` | dependencies, build, pipeline |
| `chore` | maintenance that fits nothing above |
| `revert` | undoes a commit |

```text
[PAY-142] feat(payments): add partial refund
[PAY-158] fix(orders): block cancellation after shipment
chore: update dependencies
```

## Short, not long

| Do not | Do |
|---|---|
| `feat: added the functionality that allows the user to request a partial refund of a payment` | `[PAY-142] feat(payments): add partial refund` |
| `fix: fixes several problems found in the order cancellation flow` | `[PAY-158] fix(orders): block shipped cancel` |
| a title plus five paragraphs or a list of files | one line |

No body, no bullet list, no file names. The only exception is a breaking change: `!` after the type or scope and one `BREAKING CHANGE:` line.

```text
[PAY-160] feat(payments)!: require idempotency key

BREAKING CHANGE: the Idempotency-Key header is mandatory.
```

## Rules

- One subject per commit: small and frequent is better than one large commit.
- No `wip`, `adjustments` or `fixes`: the title says what changed.
- The commit is in English. The pull request title and description are in Portuguese. The title keeps the format, with the type in English: `[CAEXA-2020] feat(payments): integra com pagamento`.
