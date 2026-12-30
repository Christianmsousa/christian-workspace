---
name: pr-description
description: Use when the user asks to create a pull request description, write a PR, or describe the changes of a branch.
---

# Pull request description

Produce a description a reviewer can read before opening the diff. Do not create or update the PR, commit or push unless the user asks for that.

## 1. Collect

Base branch: the one the user names, else the default branch of the repository (check `AGENTS.md`; some projects branch from a development branch).

```bash
git fetch --all --prune
git status --short
git log --oneline origin/<base>..HEAD
git diff --stat origin/<base>...HEAD
git diff origin/<base>...HEAD
```

Uncommitted changes are not part of the PR: say they exist. For a large diff, read it file by file rather than trusting the commit messages.

## 2. Analyze

Answer these from the diff:

- What is the single purpose? If there are several unrelated ones, tell the user and suggest splitting.
- Which modules or areas are touched?
- Is there a new or changed contract (route, payload, event, component props)?
- Is there a breaking change? Who breaks, and what do they have to do?
- Is there a manual step: migration, new environment variable, permission seed, feature flag, deploy order between services?
- Which tests were added, and which scenarios do they cover? Which checks were actually run?
- Is anything left out on purpose?
- Does the diff contain something that should not be there: debug code, secrets, unrelated formatting, generated files?

## 3. Write

Use the repository template if there is one (look for `.github/PULL_REQUEST_TEMPLATE.md`); keep its headings and checkboxes. Otherwise:

```markdown
### Description
- <why the change was needed>
- <what changed, one bullet per meaningful change>
- <breaking change or manual step, called out explicitly>

### Type
- [ ] Feature
- [ ] Bug fix
- [ ] Refactor
- [ ] Release

### How to test
1. <precondition>
2. <action>
3. <expected result>

### Risks
<what a reviewer should look at closely, or "none identified">

### Links
- Task: <link or N/A>
- Docs: <link or N/A>

### Screenshots
<before and after for visual changes, or N/A>
```

Language: the one used by the repository's template and previous PRs, else the user's. No emojis. Do not invent task links or test results.

## Good and bad bullets

| Bad | Good |
|-----|------|
| Updated OrderService | Block cancellation of shipped orders, which left stock released twice |
| Various fixes | Reject an empty reason with 400 instead of failing with 500 |
| Refactor | Move price calculation to one place; screen and receipt diverged |

Explain the why and the effect. The file list is already in the diff. For a bug fix, say the cause, not only the symptom.

## 4. Deliver

Present the text ready to paste, without wrapping the whole description in a code block. Add, outside it, anything the user should decide first: uncommitted files, mixed purposes, missing tests.

Title suggestion: follow the repository's commit convention, for example `fix(orders): block cancellation after shipment`. Writing standard: [`writing`](../../../references/shared/writing.md).
