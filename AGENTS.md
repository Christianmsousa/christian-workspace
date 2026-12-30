# AGENTS.md

Bootstrap for any coding agent (Claude Code, Codex, Cursor, others) in `<project>`. This file is small on purpose: load everything else on demand through [`.ia/README.md`](.ia/README.md). `CLAUDE.md` only imports this file, so always edit `AGENTS.md`.

> Fill every `<...>` with facts confirmed in the repository and delete the side the project does not have. Lines marked "Example" show the expected level of detail: replace them, do not keep them as rules.

## Essential commands

```bash
<run>                      # local server and port
<test>                     # all tests; note here if only one process may run at a time
<test one file or case>
<architecture tests only>
<build or type check>
<lint>
<code generation>          # when to run it (after changing what?)
```

## Running and seeing the app

<which server to reuse, how to sign in locally, where test users live (never in git), screenshot sizes>

## Stack

<languages, frameworks, database, migration tool, test tools, path aliases, local API base>

## Structure

<!-- back -->
Back-end module:

```
<module>/
  entrypoint/     controllers, payloads, listeners, jobs, internal gateways
  core/           domain, operations, services, use cases, exceptions
  dataprovider/   persistence, external gateways
```

<!-- /back -->
<!-- front -->
Front-end feature:

```
<feature>/
  <Feature>Tab
  components/
  hook/
  <sub-feature>-modal/   components/  hook/  view/  utils/
```
<!-- /front -->

Modules: `<list>`. Who owns what: <file>. Service = one domain; use case = several domains. Detail: [`layers`](.ia/references/back/layers.md) and [`feature-structure`](.ia/references/front/feature-structure.md).

## Project choices

| Choice | This project |
|--------|--------------|
| Database migrations | <edit existing ones while nothing is in production \| never edit a merged migration> |
| Backward compatibility | <required \| not required> |
| API casing and pagination | <e.g. snake_case, cursor> |
| Package manager | <npm \| yarn \| pnpm> |
| Commit format | `[TASK-123] type(scope): description`, Conventional Commits; branch `type/KEY-NUMBER-what_it_does`: skill [`commit`](.ia/skills/shared/commit/SKILL.md) |

## Rules that break the build

Only rules a test, lint or CI enforces. Examples:

- Controller → service or use case → persistence gateway → repository; a controller never reaches persistence
- A partner is not a domain: nothing named after it in `core/domain`; the core receives its own models
- A module never imports another module's `dataprovider`; contracts between modules go through internal gateways
- Scheduled jobs live in the entry point and hold no rules
- Java: plain classes only, no `record` and no nested class in `src/main/java`
- Java: Lombok; conversion by encapsulated methods, never a Mapper class or MapStruct; factory when building takes several parts
- Java: every enum has a `description` field, with `@Getter` and `@RequiredArgsConstructor`
- A partner or dependency failure answers 424, never 500; a partner business refusal is passed on
- Log messages start with `[Class][method]`, carry the id and never sensitive data
- DTOs never cross families: HTTP, between modules and partner each have their own — [`layers`](.ia/references/back/layers.md)
- No class suffixes outside the agreed list

## Invariants

One line each, with a link to the detail. Examples:

- `<tenant id>` is the data boundary: every query filters by it — [`authorization-and-errors`](.ia/references/back/authorization-and-errors.md)
- History is immutable: close the current record and create a new one — [`data-and-history`](.ia/references/back/data-and-history.md)
- Every endpoint declares its permission
- A dedicated exception for each business error, never a generic one
- Before creating a module, class, component or endpoint, find the existing equivalent and copy its shape
- Every screen handles loading, empty, error and no-permission — [`data-and-states`](.ia/references/front/data-and-states.md)
- One component family per concept; an area is a size or variant, not a new family — [`components`](.ia/references/front/components.md)

<!-- front -->
## Front-end rules

Fill with the project's real names; the links hold the general pattern.

- Components: `<component folder>`, named export, explicit props; reuse before creating — [`components`](.ia/references/front/components.md)
- Icons: only `<icon set or component>`
- Colour and type tokens: `<where they live and the few an agent needs: text, border, success, error, warning, primary>`
- Forms and modals: `<form library and shared form components>`, no raw inputs, no stacked modals — [`forms-and-modals`](.ia/references/front/forms-and-modals.md)
- Data: `<HTTP client>` -> service -> one hook per read and per write — [`data-and-states`](.ia/references/front/data-and-states.md), [`state-management`](.ia/references/front/state-management.md)
- UI language: `<language of product text>`
- Screen sizes to check: `<widths>`
- Tests: `<runner and where test files live>` — [`testing`](.ia/references/front/testing.md)

### Where to read, by symptom

| Working on | Read |
|------------|------|
| Folder layout of a feature | [`feature-structure`](.ia/references/front/feature-structure.md) |
| Screen composition and hierarchy | [`composition`](.ia/references/front/composition.md), [`design`](.ia/references/front/design.md) |
| Lists, tables, drawers | [`lists-and-drawers`](.ia/references/front/lists-and-drawers.md) |
| Tabs, steps, navigation | [`navigation`](.ia/references/front/navigation.md) |
| Radius, hit areas, spacing, numbers | [`craft`](.ia/references/front/craft.md) |
| Keyboard, focus, contrast | [`accessibility`](.ia/references/front/accessibility.md) |
| Citing a UX law | [`ux-laws`](.ia/references/front/ux-laws.md) |
<!-- /front -->

## Tone and style

- No emojis in docs, PRs, comments or answers; direct and technical; explain why, not only what
- In chat: short, plain language, readable on a phone; detail goes in the plan file
- Guides are written in English; chat replies and delivered plans follow the user's language
- JSON in a plan, doc or chat is always complete and indented
- A question or a doubt is a conversation: answer only, without editing the plan, launching agents or running a build
- Do the recommended option and say so; ask only when the work cannot proceed
- Full rules: [`writing`](.ia/references/shared/writing.md) and [`working-rules`](.ia/references/shared/working-rules.md)

## How work flows

Examples in the guides are illustrative: their classes and paths show where a piece goes, not files to search for. Use the project's names.

The agent talking to the user leads: it delegates to subagents and integrates. More than two files or a new contract means a plan first, saved in its own folder `plans/<topic>/`, and code only after approval. A visual task is only done after the rendered screen was inspected; without evidence, deliver it as pending and say why. Never commit or push without being asked.

## Token cost

- Implement with the implementer agents, not a general-purpose one; the agent file decides the model
- Read as text first; one screenshot per screen, at the end
- Build may run per wave; the full test suite runs once, at the end
- Multi-agent workflows only when the user asks

## Routing — which workflow or skill

| Request | Entry |
|---------|-------|
| "benchmark this" | agent [`benchmark`](.ia/agents/shared/benchmark.md) |
| "plan mode", "make a plan" (more than two files, new contract) | [`plan-feature`](.ia/workflows/shared/plan-feature.md) |
| "go", "implement it", "approved" on a plan | [`implement-feature`](.ia/workflows/shared/implement-feature.md) |
| Up to two files, no design decision | the lead does it directly |
| Bug or unexpected behaviour | [`debug`](.ia/workflows/shared/debug.md) |
| Back-end bug | [`debug-back`](.ia/workflows/back/debug-back.md) |
| Screen bug | skill [`debug-ui`](.ia/skills/front/debug-ui/SKILL.md), [`fix-errors`](.ia/skills/front/fix-errors/SKILL.md) for build and type errors |
| New screen or feature | skill [`new-feature`](.ia/skills/front/new-feature/SKILL.md) |
| Screen that calls a new endpoint | skill [`new-api-integration`](.ia/skills/front/new-api-integration/SKILL.md) |
| Write tests | skills [`write-tests`](.ia/skills/front/write-tests/SKILL.md) |
| Partner integration or API collection | skills [`new-feign-integration`](.ia/skills/back/new-feign-integration/SKILL.md), [`sync-api-collection`](.ia/skills/back/sync-api-collection/SKILL.md) |
| Back-end task | [`implement-back`](.ia/workflows/back/implement-back.md) |
| Implement a front-end task | [`implement-front`](.ia/workflows/front/implement-front.md) |
| Stress a screen with worst-case data | skill [`break-ui`](.ia/skills/front/break-ui/SKILL.md) |
| Create or change a screen | [`design-ui`](.ia/workflows/front/design-ui.md) |
| Same defect on many screens | [`audit`](.ia/workflows/front/audit.md) |
| New endpoint or migration | skills [`new-endpoint`](.ia/skills/back/new-endpoint/SKILL.md), [`new-migration`](.ia/skills/back/new-migration/SKILL.md) |
| Review schema or architecture | agent [`dba`](.ia/agents/back/dba.md); skills [`database-review`](.ia/skills/back/database-review/SKILL.md), [`review-architecture`](.ia/skills/back/review-architecture/SKILL.md) |
| Review code | agent [`code-reviewer`](.ia/agents/shared/code-reviewer.md) |
| Contract for the front-end | agent [`frontend-integration`](.ia/agents/back/frontend-integration.md) |
| Decide composition before building a screen | skill [`design-plan`](.ia/skills/front/design-plan/SKILL.md) |
| Review a built screen | skill [`design-review`](.ia/skills/front/design-review/SKILL.md), agents [`design-critic`](.ia/agents/front/design-critic.md), [`accessibility-reviewer`](.ia/agents/front/accessibility-reviewer.md) |
| Write or update a document or spec | skills [`write-doc`](.ia/skills/shared/write-doc/SKILL.md), [`write-spec`](.ia/skills/shared/write-spec/SKILL.md); [`update-docs`](.ia/workflows/shared/update-docs.md) |
| Describe a pull request | skill [`pr-description`](.ia/skills/shared/pr-description/SKILL.md) |
| Map an unfamiliar area | skill [`discover-project`](.ia/skills/shared/discover-project/SKILL.md) |
| Keep something learned | [`memory-promotion`](.ia/workflows/shared/memory-promotion.md) |

Full map: [`.ia/README.md`](.ia/README.md).

## Canonical knowledge

Code and tests > ADRs and docs > `.ia/references/` > memory. Temporary specs live in `.spec/`. Edit guidance only in `.ia/` and in this file; `.claude/` and `.cursor/` are adapters.
