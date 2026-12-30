# Feature structure

One shape for every feature, so whoever knows one module can open any other and find the same things in the same places. Read it before creating or moving front-end files. If the project already has a consistent shape of its own, copy that and report the difference.

## Folders

A feature has its screen at the root and subfolders by role. Each modal, drawer or panel is its own folder with the same roles inside. Nothing else lives at the root.

```text
<pages>/<feature>/
  <Feature>Screen            screen entry: composes blocks, holds no rules
  index                      public entry
  components/                blocks used only by this feature
    primitives/              small atoms used only here (dot, tag, avatar)
  hook/                      screen logic: which overlay is open, selection, filters
  utils/                     pure functions
  view/                      read-only sub-screens, when they exist
  __tests__/
  <thing>-modal/             one folder per overlay
    <Thing>Modal             shell: renders only
    components/  hook/  utils/  __tests__/
    steps/ or tabs/          only when the overlay uses steps or tabs

<api>/client/             written once: endpoints, ApiError, HTTP client
<api>/<domain>/           wire and domain, no React
  payload/                one request and one response per route
  domain/                 classes screens use, mapped by fromApi
  <domain>Service         only user of the endpoints and payloads

<shared-data>/<domain>/   hooks shared across screens
  use<Domain>Service      only place that constructs the service
  <domain>QueryKeys       one factory per domain
  <domain>Errors          codes to messages
  use<Entity>             one hook per read
  use<Verb><Entity>       one hook per write
  __tests__/
```

Surfaces that behave differently are separate folders even when they show the same record (a hover card and a full modal, for example).

## Dependency direction

```text
component -> screen logic -> data hook -> service -> HTTP client -> API
```

| Layer | Owns | Never does |
|---|---|---|
| Component | rendering, user events | calls a service, builds a request |
| Screen logic | open overlay, selection, filters, derived view state | talks to HTTP |
| Data hook | cache, query keys, pagination, invalidation | imports from a screen folder |
| Service | request building, wire-to-domain mapping | holds state, shows messages |
| HTTP client | transport, auth headers, interceptors | knows about features |

Never skip a layer. Screens never read raw payloads.

## Where does this go?

| You are writing | It goes in |
|---|---|
| Markup used once by this screen | `components/` of the feature |
| Markup used by a second feature | shared component folder, after checking usages |
| "Which dialog is open", selected row, filter values | screen logic in `hook/` |
| Form values, step index, submit handler of an overlay | that overlay's `hook/` |
| A read or write of server data | the domain data folder |
| A calculation with no UI and no network | `utils/`, with a test |
| Turning a payload into what screens use | the domain type or service mapper |
| Formatting a date, amount or plural | the shared formatter, never inline |

A component moves to the shared folder only when a second feature imports it. Search for usages before promoting; do not promote "because it might be reused".

## Naming

- Components: one per file, PascalCase, named export only, explicit props type, an index entry per folder.
- Logic hooks: `use<Thing>`, file named exactly after the export, casing included. A case-sensitive build machine fails where a case-insensitive laptop passes.
- Writes read as verbs (`useArchiveItem`), reads as nouns (`useItem`, `useItemList`).
- Utilities: pure functions in their own files. No UI, no network, no hidden clock (pass "now" as a parameter). Each one is tested.
- A file with UI markup has the UI extension; a logic file does not. A logic file that builds markup is a component waiting to be extracted.

## Screen logic

One unit of logic per screen owns the screen state, including which overlay is open. It returns grouped values that stay stable when unrelated things change:

```ts
const thread = useMemo(() => ({ id, open, close }), [id, open, close])

return { list, thread, details, actions }
```

A flat object with twenty keys and inline arrows re-renders every memoized child. Each overlay's own logic owns its form and steps ([forms and modals](forms-and-modals.md)).

## Formatting

Dates, money, numbers, file sizes, plurals and names go through the project's shared formatters. Do not call the platform formatting APIs inline in a component or hook: one rule must change in one place. If a formatter is missing, add it to the shared place with a test; do not make a feature-local copy.

## Code style that survives review

- `if`, `else`, `for` and `while` always take a braced block, even for a single `return`. Enforce with the lint rule `curly: ["error", "all"]`.
- No lint or type suppression comments; fix the cause.

```ts
// wrong
if (!draft) return fallback

// right
if (!draft) {
  return fallback
}
```

## Signals to split

Not lint rules, only prompts to look again:

| Signal | Usual fix |
|---|---|
| Component past about 250 lines | extract sections or a sub-view |
| More than about 8 callback props | group them into one `actions` object |
| One hook doing data, layout and messages | split by concern |
| Helper components declared below the main export | move to their own files |
| Positional arguments growing on a key or service method | pass an object |

## Before opening the change

- [ ] New files follow the folder layout; each overlay has its own folder
- [ ] No service is constructed outside its accessor; no component calls a service
- [ ] Every write goes through a mutation unit with shared error handling
- [ ] Query keys come from the factory and use object parameters
- [ ] Screen logic returns stable grouped objects
- [ ] Utilities and reducers have tests
- [ ] Any size signal left in place has a reason

## Related

[Components](components.md), [data and states](data-and-states.md), [API integration](../../skills/front/new-api-integration/SKILL.md), [testing](testing.md), [React and Next.js](../../stacks/react-next.md).
