# christian-workspace

A guidance template for AI coding agents (Claude Code, Cursor, Codex). It holds how to plan, implement, review and document, for back-end, front-end or both. It is not tied to any project.

## The idea

- One source: everything lives in `.ia/`. Tool folders only point to it.
- Small entry point: `AGENTS.md` says what the project is and where to go. The rest is loaded only when the task needs it.
- One rule in one place: the other files link to it.

## What is in here

| Path | What it is |
|------|------------|
| `AGENTS.md` | entry point: commands, stack, rules, routing. The only file to fill in |
| `CLAUDE.md` | one line that imports `AGENTS.md`, for Claude Code |
| `.ia/workflows/` | step by step: plan, implement, debug, design a screen, audit |
| `.ia/agents/` | roles: planner, implementers, reviewers, database, design |
| `.ia/skills/` | one task each: write a document, new endpoint, review a screen |
| `.ia/references/` | patterns to consult: layers, API, data, components, forms, accessibility |
| `.ia/stacks/` | what is true for one technology only |
| `.ia/memory/` | facts learned that cannot be read from the code |
| `.claude/`, `.cursor/` | adapters: shortcuts to `.ia/` and tool settings |
| `.github/` | pull request template and a CI skeleton |
| `plans/` | one folder per plan, with numbered files (`00-index.md` first) |

Workflows, agents, skills and references are split into `shared/`, `back/` and `front/`.

## Use it in a project

Needs `git`, `bash` and `python3`. From this folder, with `P` pointing to the project root:

```bash
for f in .ia .claude .cursor .github AGENTS.md CLAUDE.md; do [ -e "$P/$f" ] && echo "merge by hand: $f" || cp -a "$f" "$P/"; done
```

`cp -a` keeps the shortcuts. `plans/` is not copied: it holds this template's own plans, and the project creates its own on the first plan.

Then, inside the project:

1. One side only: `python3 .ia/scripts/prune-side.py front` removes the front-end (`back` removes the back-end), with its links.
2. Ask the agent: "Read the repository and fill in the `<...>` marks in AGENTS.md. Write only what you confirmed in the code. Show me the plan first."
3. Fill the build and test commands in `.github/workflows/ci.yaml` and in `.claude/launch.json`.
4. Run `.ia/scripts/check-links.sh`.

What a filled line looks like:

```text
<test one file or case>   ->   npm test -- --testPathPattern="useOrders"
Database migrations       ->   never edit a merged migration
```

## Day to day

| You say | What happens |
|---------|--------------|
| "make a plan for X" | the agent investigates, saves the plan in `plans/<topic>/` and waits |
| "approved" | the implementers run it in waves and verify |
| "this is broken" | the debug workflow finds the cause before changing code |
| "review this screen" | design and accessibility reviews with the rendered screen as evidence |
| "write the PR" | the description follows the template |

## Change the guidance

Edit only `.ia/` and `AGENTS.md`. A new mistake becomes a rule in `references/`. Run the link check after moving or renaming a file.
