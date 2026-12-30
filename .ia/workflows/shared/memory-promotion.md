---
description: Decides what from the current work becomes persistent memory.
---

# Workflow: memory-promotion

Agent: [`memory-curator`](../../agents/shared/memory-curator.md). Policy and entry format: [`memory/README`](../../memory/README.md).

Run at the end of a feature, or when the user says to remember or forget something. Never run it automatically on every session.

## Steps

1. **Collect candidates** from `memory/active/`, corrections the user gave, approaches confirmed as right that were not obvious, and design decisions with no official home. Skip progress notes, command output and anything the repository already shows.
2. **Apply the curator's six checks** to each candidate.
3. **Confirm with the user** before writing `user` or `feedback`: list the proposed entries in one short message.
4. **Write** with `verified:` set to today and add a line to [`INDEX`](../../memory/INDEX.md).
5. **Prune**: expired entries, duplicates of `AGENTS.md`, references or docs, and entries naming a path, version or constraint that no longer holds. Re-validate entries older than 90 days.
6. **Graduate** decisions: one that is now documented moves to the canonical document and leaves memory; one with rejected alternatives becomes an ADR.
7. **Clear** `active/` for the finished task.
8. **Report** per candidate: discarded, linked, promoted, merged or deleted, with the reason.

A request to forget is applied directly: remove the entry and its index line.
