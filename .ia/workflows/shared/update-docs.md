---
description: Updates or creates project documentation after a code change. Decides between a new doc and an existing one, then follows the write-doc skill.
---

# Workflow: update-docs

Input: the code change or doc request (`$ARGUMENTS` if the tool provides it). Skill: [`write-doc`](../../skills/shared/write-doc/SKILL.md), which holds the types, templates and checklists.

## 1. Find what changed

With no explicit subject, read the diff and list the externally visible changes: routes, fields, permissions, errors, business rules, configuration, screens, removed behavior. Internal refactors with the same behavior need no doc change; say so and stop.

## 2. Find what mentions it

Search the docs folder and `AGENTS.md` for the route, field, rule or component name, old names included.

## 3. Decide

| Situation | Action |
|-----------|--------|
| A doc on this subject exists | update it, only the affected parts |
| None exists and the change is visible to a user or integrator | create it in the existing docs folder |
| A business rule changed | update or add the concept doc |
| A durable decision with rejected alternatives | say that an ADR is needed; write it only if asked |
| A feature was disabled or removed | move or mark its doc and fix the links |

## 4. Read the current code

Entry points, permissions, inputs and outputs, errors. Never write from memory or from the plan: what was merged may differ.

## 5. Write and check

Follow the skill. Then confirm that related documents link both ways, every link resolves, indexes list new files, and examples match the current contract.

## 6. Report

File updated or created, changes applied, related documents affected, and anything that could not be verified.
