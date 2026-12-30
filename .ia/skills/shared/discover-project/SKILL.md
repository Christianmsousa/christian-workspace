---
name: discover-project
description: Use at the start of a session, on an unfamiliar repository or before planning to get a short, read-only report of the project state - stack, structure, recent activity, entry points and checks.
---

# Discover the project

Read-only: write nothing, install nothing, start no server and run no migration. Use the commands listed in `AGENTS.md`; do not guess them.

## 1. Instructions

Read `AGENTS.md`, then the root `README.md`. Note the declared commands, conventions and forbidden actions.

## 2. Stack and structure

- Manifest files (`package.json`, `pom.xml`, `build.gradle`, `pyproject.toml`, `go.mod` and so on): language, framework and main versions.
- Lockfiles: which package manager the project uses.
- Top-level folders. Say whether it is back, front or both, and monorepo or single.
- Local infrastructure: compose files, `.env.example` (names only; never open real secret files).

## 3. Recent activity

```bash
git status --short
git branch --show-current
git log --oneline -20
git log --since="30 days ago" --name-only --pretty=format: | cut -d/ -f1-3 | sort | uniq -c | sort -rn | head -15
```

Report the most changed modules and any uncommitted work, which may belong to the user or to another session.

## 4. Back, if present

- Entry points: routes, controllers, handlers, consumers and scheduled jobs.
- Domain modules and how layers are separated.
- Latest migration and how the schema is managed.
- How authorization is declared.

## 5. Front, if present

- Routes or screens, and feature folders.
- Shared component folder, form and table components.
- Data fetching: client, service layer, cache.
- Tokens or theme file.

## 6. Checks

Run the quick ones (type check, lint, unit tests) and report real failures with the first lines of output. Run one test process at a time. If a check needs a service that is not running or would take very long, say so instead of running it.

## 7. Gaps

Where docs or `AGENTS.md` disagree with the code: a command that does not exist, a folder that moved, a documented pattern the code no longer follows. The code wins.

Write nothing. A durable finding that cannot be derived from the code is left as a candidate for [`memory-promotion`](../../../workflows/shared/memory-promotion.md).

## Report

In the user's language, direct, no emojis, up to 300 words.

```text
Project: <what it is, one line>
Stack: <language, framework, package manager>
Layout: <main folders and their role>
Recent: <active modules, uncommitted work>
Entry points: <back and/or front>
Checks: <command: result, or why not run>
Gaps: <docs versus code, or none>
Suggested reading for this task: <up to 5 paths>
```
