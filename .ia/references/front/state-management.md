# UI state management

Read it before wiring search, filters, or anything that waits on data. Model the screen as a small state machine: states are mutually exclusive, transitions come from explicit conditions, and each state is rendered in one place.

## The states of a data screen

| State | Shows | Offers |
|---|---|---|
| Initial loading | placeholder shaped like the content, `aria-busy` | nothing |
| Background refresh | the data, marked as refreshing; never blanked | |
| First-use empty | what this is | the action that creates the first one |
| No results | that the search or filter matched nothing, and what was searched | clear or broaden |
| Recoverable error | what failed, in plain words | retry |
| Blocking error | why the screen cannot work | way out |
| Permission denied | that access is missing and who can give it | never an empty list |
| Disabled action | the reason, reachable | |
| Partial | what arrived and what failed | retry the rest |
| Success | the result on screen, not only in a transient message | next step |
| Empty but valid | zero is a value (a balance of 0), not an empty state | |

"Still loading" is never rendered as "empty". First-use empty and no-results are different states: offering "create the first one" to someone whose filter is wrong is a bug.

## Derive, do not store

Compute state flags from data and inputs during render. Storing `isEmpty` in its own state is how two flags disagree.

```ts
const hasSearch = searchTerm.trim().length > 0
const isSearchPending = searchTerm.trim() !== debouncedSearchTerm.trim()
const hasResults = items.length > 0
```

## Render order

The placeholder comes first: it is driven by the delayed flag of the **first load only**, so it keeps its minimum time and never blanks data during a refresh. Then results, then errors, and "nothing to show" only once the answer for the current input has arrived.

```tsx
const showSkeleton = useDelayedLoading(isLoading) // first load, not background fetches

if (showSkeleton) {
  return <ResultsSkeleton />
}
if (hasResults) {
  return <Results items={items} />
}
if (error) {
  return <ErrorState onRetry={refetch} />
}
if (isPending || isPlaceholderData || isSearchPending) {
  return <div aria-busy="true" className={className} />
}
return hasSearch ? <NoResults term={searchTerm} /> : <FirstUseEmpty />
```

- `isPending` means there is no answer yet; it is also true for a disabled query, where the loading flag is false.
- `isSearchPending` covers the debounce window, when the request has not caught up with the input.
- `isPlaceholderData` covers data kept from the previous request while the next one runs.
- A query disabled on purpose (nothing selected, term too short) gets its own branch before these, saying what is missing. Otherwise it stays busy forever.

## Search

Keep two values with two jobs:

| Value | Used for |
|---|---|
| `searchTerm` (live) | the input, highlighting, which state to show, local filtering |
| `debouncedSearchTerm` | the request and the query key, nothing else |

```ts
const searchTerm = watch('search')
const debouncedSearchTerm = useDebounce(searchTerm, 300)
```

- 300 ms is a sound default; go to about 500 ms for expensive searches.
- Debounce once. If the data hook already debounces, pass it the live value.
- When the box is cleared, the live value empties before the debounced one: treat the difference as pending, not as first-use empty.
- Keep the search field visible when the search returns nothing.
- If a field is only shown once there is something to search, remember that the person has typed (`hasInteracted`) so it does not vanish mid-edit.
- Independent searches on one screen keep independent values and states.
- Do not swallow Enter or debounce a field that receives a hardware scanner.

## Search surfaces

| Surface | For | Not for |
|---|---|---|
| Scoped search | finding a record within one set | navigating the product |
| Global search | finding anything by name | running commands |
| Command palette | commands and destinations for keyboard users | records that need ranking or facets |
| Expandable search | a toolbar too tight for a field | a primary task |

- Match the way people name things; prefix-only matching fails when they recall the middle of a name.
- A placeholder may name the searchable fields. It does not replace a label.
- Keep results from reflowing under the pointer; never leave old results looking current.
- Suggestions look different from results.
- Recent searches help only people who repeat queries.
- A palette is never the only way to a command; show each shortcut next to it.
- Autocomplete keyboard: focus stays in the input, arrows move the highlight, Enter accepts, Escape closes without losing the typed text.

## Filters

- Applied filters are always visible and removable one by one.
- A filter inside a modal still shows its applied state outside it.
- Filters that should survive reload or be shared live in the address.
- Changing a filter resets pagination and selection that no longer apply.
- Announce the new result count (see [accessibility](accessibility.md)).

## Loading without flashing

A placeholder that appears for 80 ms reads as a glitch. Delay the placeholder, not the data.

- Wait about 200 ms before showing it; once shown, keep it at least about 400 ms.
- While waiting, render neither placeholder nor empty state, keep the block's height and class names.
- Check the delayed flag **before** the raw loading flag, or the minimum visible time is lost.
- The component that draws the placeholder owns the delay. Never delay the same flag twice (the waits add up).
- When several queries feed one screen, give every part the same combined flag.
- "Load more" shows its placeholder at once; so does anything the person just asked for.
- Flags used for logic (enabling a query, consuming a link) are never delayed.

One shared delayed-loading hook per project; an implementation is in [React and Next.js](../../stacks/react-next.md).

| Expected wait | Show |
|---|---|
| Under 0.1 s | nothing |
| About 1 s | that something happened (placeholder, button spinner) |
| Several seconds | a sentence saying what is happening |
| Near 10 s or unknown | progress, and a way to leave |

## Long actions and failure

- The trigger owns the loading state; disable the trigger, not the screen.
- Every wait has an exit.
- After a failure, say whether anything actually happened.

## Checklist

- [ ] Every state in the table is decided, including "not applicable, because"
- [ ] Flags are derived, and only one branch can render
- [ ] Request uses the debounced value; UI uses the live one
- [ ] Clearing the search does not flash first-use empty
- [ ] No placeholder flash on fast loads
- [ ] Error has a retry; permission has its own message
