# Codex adapter

Codex reads the root `AGENTS.md` directly; no extra wiring is needed. `AGENTS.md` routes to `.ia/` the same way for every tool.

- Workflows, agents and skills are read as plain Markdown: ask for them by path or name. Slash commands and agent frontmatter do not apply.
- Without subagents, the main session plays each role in turn and keeps the same limits: the reviewer does not fix, the planner does not implement.
- Metadata a tool requires next to a skill (for example a UI descriptor) stays in that tool's local setup, so skills remain provider-neutral.
