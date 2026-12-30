# Components

Read it before creating or changing a shared component, or choosing one for a task. The recurring failure is rarely a missing component; it is choosing the wrong family and composing it wrong.

## Find before creating

1. Search the shared component folder for the **concept** ("field", "status pill"), not for the area you are in.
2. Read what the area's existing component does. A thin wrapper (height, radius, padding over a shared one) is a size, not a new family.
3. Decide:

| What the code shows | Action |
|---|---|
| Existing component fits | use it |
| Small difference | add a variant or size to it |
| Different behavior or anatomy, with a reason you can write down | new family, named for the concept |
| Nothing exists | build it as a shared component, with the product area as a variant axis |

One family per concept. A product area is a variant axis, not a new family. A hand-made substitute for an existing component is a defect, even when it looks good. If the system cannot express something needed, report the gap; a screen task does not authorize a repository-wide migration.

Changing a shared component edits every screen that uses it. List the usages first and consolidate one family at a time, with agreement.

## Contract

- Named export only, one public entry file per component folder.
- Explicit props type. Accept an extra class or style hook, empty by default.
- Variants are declared in one place, not assembled from conditionals at each call site.
- The component renders. Fetching, permissions and business rules stay with its owner.
- Prefer the native element (`button`, `a`, `input`, `select`, `dialog`): it already carries role and keys.

```text
<components>/<name>/
  index           public entry
  <Name>          main implementation
  types           only when types are shared or large
  <Name><Part>    sub-parts
```

## Simple, barrel or compound

| Shape | When |
|---|---|
| One component with props | single responsibility, few options (about three props) |
| Barrel of siblings | related pieces used independently |
| Compound (`Field.Root`, `Field.Label`, `Field.Control`) | several parts the caller arranges; shared state lives in the root |

```tsx
export const Panel = { Root: PanelRoot, Header: PanelHeader, Body: PanelBody, Footer: PanelFooter }

<Panel.Root>
  <Panel.Header title="Title" />
  <Panel.Body>{content}</Panel.Body>
</Panel.Root>
```

Compound parts that share state use a context, and the consuming hook fails loudly outside the provider:

```ts
export function usePanel() {
  const context = useContext(PanelContext)
  if (!context) {
    throw new Error('usePanel must be used within Panel.Root')
  }
  return context
}
```

### Composition pattern, end to end

> `Card` below is an example, not a component of the project. Before creating one, search for what already exists ([find before creating](#find-before-creating)). The folder goes in the project's shared components; a part used by one feature stays in that feature.

The parts live in one folder and the `index` publishes them as one name. The caller imports `Card` and arranges the parts; it never imports a part file. See [Composite](https://refactoring.guru/design-patterns/composite) and [compound components](https://www.patterns.dev/react/compound-pattern/).

```text
<components>/card/
  index.ts          the only public import
  CardRoot.tsx      holds the shared state
  CardHeader.tsx
  CardBody.tsx
  cardContext.ts
```

`card/cardContext.ts`:

```ts
import { createContext, useContext } from 'react'

export const CardContext = createContext<{ isOpen: boolean; toggle: () => void } | null>(null)

export function useCard() {
  const context = useContext(CardContext)
  if (!context) {
    throw new Error('useCard must be used within Card.Root')
  }
  return context
}
```

`card/CardRoot.tsx`:

```tsx
import { ReactNode, useState } from 'react'
import { CardContext } from './cardContext'

export function CardRoot({ children, className = '' }: { children: ReactNode; className?: string }) {
  const [isOpen, setIsOpen] = useState(true)

  return (
    <CardContext.Provider value={{ isOpen, toggle: () => setIsOpen((current) => !current) }}>
      <section className={className}>{children}</section>
    </CardContext.Provider>
  )
}
```

`card/CardHeader.tsx`:

```tsx
import { useCard } from './cardContext'

export function CardHeader({ title, className = '' }: { title: string; className?: string }) {
  const { isOpen, toggle } = useCard()

  return (
    <button type="button" aria-expanded={isOpen} onClick={toggle} className={className}>
      {title}
    </button>
  )
}
```

`card/CardBody.tsx`:

```tsx
import { ReactNode } from 'react'
import { useCard } from './cardContext'

export function CardBody({ children, className = '' }: { children: ReactNode; className?: string }) {
  const { isOpen } = useCard()

  return isOpen ? <div className={className}>{children}</div> : null
}
```

`card/index.ts`:

```ts
import { CardBody } from './CardBody'
import { CardHeader } from './CardHeader'
import { CardRoot } from './CardRoot'

export const Card = { Root: CardRoot, Header: CardHeader, Body: CardBody }
```

Use:

```tsx
<Card.Root>
  <Card.Header title="Delivery" />
  <Card.Body>{address}</Card.Body>
</Card.Root>
```

Do not build a compound component for something three props can express.

## Variant or property

A variant is a visually or structurally distinct state (size, tone, selected). A content change is a property. A variant per content shape makes the style definition unreadable. Two single-purpose components that differ on one axis should be one family with a variant.

## Choose the family by the task

| Need | Family |
|---|---|
| Change what is shown in place | tabs |
| Set one value among 2 to 4 visible options | segmented control or radio group |
| Pick from up to about 7 stable, recognizable options | select |
| Pick from 8 to a few hundred | filterable combobox |
| Larger or remote set, or creating new values | autocomplete |
| Options that must all be seen to decide | list rows with a marker |
| Show which filters are applied | removable chips (never to pick from a visible set) |
| Compare the same fields across many records | table |
| Scan records and open one | list or cards |
| Go to another place | link in navigation, not a menu |
| Run a command on an item | button; a menu button when there are several |
| Setting that applies at once | switch |
| Choice that applies on submit | checkbox |

Choosing the wrong family is not a styling problem and survives every round of polish.

## Actions

| Situation | Rule |
|---|---|
| Hierarchy | one primary per decision context; secondary visibly quieter |
| Three or more calls to action | drop the rest to a tertiary or text style |
| Footer | primary last; back or cancel first or far side |
| Destructive | set apart by space, not only color; dangerous tone; correct verb |
| Icon-only | only when unambiguous to a first-time user; accessible name; legal target |
| Peers on one object | a toolbar: one tab stop, arrows move inside |
| One dominant action with variants | split button: two native buttons, two names |
| Work in progress | the button owns it: disabled, spinner, progress label; no second spinner |

Keep controls next to the content they affect. Do not repeat one action in two places on a surface. An action on a row appears with the row and is reachable without hover. Use distinct verbs when consequences differ: removing a draft is not the same as reversing something that already happened.

## Anatomy

- Height comes from a size ladder, a few named sizes per component. Do not set one-off heights.
- Padding scales with the control, not with the screen; horizontal padding is roughly a third to half of the height.
- Gaps inside a component are tighter than gaps between components; every value comes from the spacing scale.
- Leading icon and trailing action sit in **fixed-width slots**, so repeated rows align whether or not the icon is present.
- A leading icon classifies; a trailing icon says what happens next (chevron, external link).
- Icon size follows the text size it accompanies; the icon-to-label gap is set once per family. Optical nudges live inside the component, never at the call site.
- A border, background or shadow must earn its place. If spacing already groups, the surface is redundant.
- The hit area may be larger than the drawing.

## Density

- Density is a size choice on the component, unless the project already has a global density setting. Adding one is a system change, not a screen decision.
- It follows the task: compact for comparing many rows, comfortable for occasional or complex work and for touch.
- The minimum target size of the context overrides density ([accessibility](accessibility.md)).
- Regions of one screen need not share a density; uniform density everywhere hides what matters.

## States owed

Before calling a component done, decide each one or say why it does not apply. "Not applicable" is an answer; silence is not.

| State | Note |
|---|---|
| Rest | |
| Hover | does not exist on touch; never the only affordance |
| Focus-visible | visible, with enough contrast on its background |
| Active | immediate feedback |
| Selected | distinct from both hover and focus |
| Disabled | the reason is reachable somewhere |
| Loading | owned by the component |
| Error | never color alone |
| Read-only | differs from disabled: the value matters, it cannot change here |
| Partial or indeterminate | when the domain has it |
| Empty | a component with no content still has a shape |

A state change never shifts the layout: reserve border and bold width, and keep the clicked control where it was.

## Common mistakes

| Mistake | Instead |
|---|---|
| New field or button family for one area | size or variant on the existing one |
| Conditional class strings at each call site | a declared variant |
| Component that fetches its own data | owner fetches, component receives |
| `div` with a click handler | `button` or `a` |
| Card around every group | spacing |
| Chips used to choose among visible options | list rows or segmented control |

## Related

[Craft](craft.md), [composition](composition.md), [accessibility](accessibility.md), [lists and drawers](lists-and-drawers.md), [feature structure](feature-structure.md).
