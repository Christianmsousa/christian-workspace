# `.ia/`

Tool-neutral guidance. The entry point is [`AGENTS.md`](../AGENTS.md). Load only what the task asks for.

| Concept | Is | Where | Does not hold |
|---------|----|-------|---------------|
| Workflow | HOW agents and skills are chained, with gates | `workflows/` | capability detail |
| Agent | WHO thinks: role, limits, context | `agents/` | procedures, copied rules |
| Skill | WHAT can be invoked, one capability | `skills/` | personas, orchestration |
| Reference | stable knowledge | `references/` | temporary findings |
| Stack | what is true for one technology only | `stacks/` | general rules |
| Memory | validated facts that cannot be derived | `memory/` | logs, counters |
| Adapter | wiring for one tool | `adapters/` | rules |

Workflows, agents, skills and references are split into `shared/`, `back/` and `front/`. Claude Code does not scan skill subfolders, so `.claude/skills/` holds one symlink per skill: add the link when you add a skill. Skill names are unique across sides.

## Workflows

| Side | Files |
|------|-------|
| shared | [`debug`](workflows/shared/debug.md), [`implement-feature`](workflows/shared/implement-feature.md), [`memory-promotion`](workflows/shared/memory-promotion.md), [`plan-feature`](workflows/shared/plan-feature.md), [`update-docs`](workflows/shared/update-docs.md) |
| back | [`debug-back`](workflows/back/debug-back.md), [`implement-back`](workflows/back/implement-back.md) |
| front | [`audit`](workflows/front/audit.md), [`design-ui`](workflows/front/design-ui.md), [`implement-front`](workflows/front/implement-front.md) |

## Agents

| Side | Files |
|------|-------|
| shared | [`planner`](agents/shared/planner.md), [`code-reviewer`](agents/shared/code-reviewer.md), [`memory-curator`](agents/shared/memory-curator.md), [`benchmark`](agents/shared/benchmark.md) |
| back | [`implementer-back`](agents/back/implementer-back.md), [`test-engineer-back`](agents/back/test-engineer-back.md), [`dba`](agents/back/dba.md), [`frontend-integration`](agents/back/frontend-integration.md) |
| front | [`implementer-front`](agents/front/implementer-front.md), [`ui-designer`](agents/front/ui-designer.md), [`design-critic`](agents/front/design-critic.md), [`accessibility-reviewer`](agents/front/accessibility-reviewer.md) |

Add an agent only for a recurring responsibility with its own way of thinking and context.

## Skills

| Side | Files |
|------|-------|
| shared | [`commit`](skills/shared/commit/SKILL.md), [`discover-project`](skills/shared/discover-project/SKILL.md), [`release`](skills/shared/release/SKILL.md), [`pr-description`](skills/shared/pr-description/SKILL.md), [`write-doc`](skills/shared/write-doc/SKILL.md), [`write-spec`](skills/shared/write-spec/SKILL.md) |
| back | [`database-review`](skills/back/database-review/SKILL.md), [`new-endpoint`](skills/back/new-endpoint/SKILL.md), [`new-feign-integration`](skills/back/new-feign-integration/SKILL.md), [`new-migration`](skills/back/new-migration/SKILL.md), [`review-architecture`](skills/back/review-architecture/SKILL.md), [`sync-api-collection`](skills/back/sync-api-collection/SKILL.md) |
| front | [`break-ui`](skills/front/break-ui/SKILL.md), [`new-api-integration`](skills/front/new-api-integration/SKILL.md), [`debug-ui`](skills/front/debug-ui/SKILL.md), [`design-plan`](skills/front/design-plan/SKILL.md), [`design-review`](skills/front/design-review/SKILL.md), [`fix-errors`](skills/front/fix-errors/SKILL.md), [`new-feature`](skills/front/new-feature/SKILL.md), [`write-tests`](skills/front/write-tests/SKILL.md) |

## References

| Side | Read when | Files |
|------|-----------|-------|
| shared | any work | [`working-rules`](references/shared/working-rules.md), [`writing`](references/shared/writing.md) |
| back | back-end task | [`api-contract`](references/back/api-contract.md), [`authorization-and-errors`](references/back/authorization-and-errors.md), [`configuration`](references/back/configuration.md), [`custom-annotations`](references/back/custom-annotations.md), [`data-and-history`](references/back/data-and-history.md), [`design-patterns`](references/back/design-patterns.md), [`history-timeline`](references/back/history-timeline.md), [`layers`](references/back/layers.md), [`logging-and-observability`](references/back/logging-and-observability.md), [`state-flows`](references/back/state-flows.md), [`testing`](references/back/testing.md) |
| front | front-end task | [`accessibility`](references/front/accessibility.md), [`components`](references/front/components.md), [`composition`](references/front/composition.md), [`craft`](references/front/craft.md), [`data-and-states`](references/front/data-and-states.md), [`design`](references/front/design.md), [`feature-structure`](references/front/feature-structure.md), [`forms-and-modals`](references/front/forms-and-modals.md), [`lists-and-drawers`](references/front/lists-and-drawers.md), [`navigation`](references/front/navigation.md), [`state-management`](references/front/state-management.md), [`testing`](references/front/testing.md), [`ux-laws`](references/front/ux-laws.md) |

## Stacks

[`java-errors`](stacks/java-errors.md), [`java-spring`](stacks/java-spring.md), [`react-next`](stacks/react-next.md).

## Integrity

[`scripts/check-links.sh`](scripts/check-links.sh) fails on a broken link or `.ia/` path. Run it after moving or renaming.
