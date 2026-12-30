# Cursor adapter

| Path | Content |
|------|---------|
| `.cursor/rules/hub.mdc` | `alwaysApply` rule containing only `@AGENTS.md` |

`AGENTS.md` carries the routing table; nothing else is always on. Keep the rule a pointer: a rule copied into `.cursor/` drifts from `.ia/`.

- In plan mode, follow [`plan-feature`](../../workflows/shared/plan-feature.md) before writing the plan; it owns the section list. If the plan view does not render tables, use headings and short paragraphs.
- Agents and skills are read as plain Markdown when the task calls for them.
- Tool-specific configuration (for example MCP servers) is set in the tool and documented here.
