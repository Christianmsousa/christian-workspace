# Claude Code adapter

Claude Code discovers guidance from fixed paths, so these are pointers into `.ia/`, not copies. Rules never live in an adapter.

| Path | Resolves to | Purpose |
|------|-------------|---------|
| `CLAUDE.md` | `@AGENTS.md` import | loads the entry point |
| `.claude/agents` | `.ia/agents` (symlink) | subagents |
| `.claude/skills/<name>` | `.ia/skills/<side>/<name>` (one symlink per skill) | skills; subfolders are not scanned, so each skill is linked |
| `.claude/commands` | `.ia/workflows` (symlink) | workflows as slash commands |
| `.claude/settings.json` | n/a | shared permissions |
| `.claude/settings.local.json` | n/a | personal, kept out of git |

## Setting up or copying

- Preserve symbolic links when copying to another project (`cp -a`).
- Check them with `ls -l .claude`; a copied folder instead of a link silently drifts.
- Restart the session after adding an agent, skill or command.

## Behavior to know

- Workflows sit in subfolders, so commands carry the folder name, for example `/shared:plan-feature`.
- Workflow files have a `description` frontmatter and may use `$ARGUMENTS`; other tools read them as plain Markdown.
- Agent frontmatter (`model`, `disallowedTools`) is specific to this tool; other tools ignore it.
- Durable memory is `.ia/memory/`, not the tool's private memory under the user's home.

## Hooks

Optional shell commands run on events (`PreToolUse`, `PostToolUse`, `Stop`, `Notification`), configured under `hooks` in `.claude/settings.local.json`. Keep them fast and quiet. Example, a quick check after each edit:

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "<the project's quick check> 2>&1 | tail -20"
          }
        ]
      }
    ]
  }
}
```

A hook runs with your permissions: review any hook before adding it. Confirm the current event names and input format in the tool's documentation.
