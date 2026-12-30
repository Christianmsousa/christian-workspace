# Testing

Read it before writing or reviewing front-end tests. Commands and runner come from the project; use its package manager. Setup examples per library are in [React and Next.js](../../stacks/react-next.md).

## What to test

| Unit | Cover | Priority |
|---|---|---|
| Utilities, schemas, mappers, realtime reducers | inputs, outputs, every branch, edges (empty, null, zero, boundary) | first |
| Data hooks | enabled guard, calls made, invalidation, failure | high |
| Screen and overlay logic | initial state, each handler, reset on close | high |
| Components | what the person sees and does, each conditional state | high |

States to consider for each: initial, loading, empty, no results, error, permission denied, success, double submit, failed write.

## Before writing

1. Read the whole target file: exports, dependencies, state, effects, parameters.
2. List scenarios as sentences.
3. Decide what is mocked (the boundary) and what is real.
4. Copy the nearest existing test for setup.

## Conventions

- Tests in `__tests__/` next to the code, one file per unit, grouped with `describe` by behavior, not split into many files per unit.
- Name: `When [condition] then [behavior]`.
- Arrange, act, assert. One behavior per test.
- Shared fixtures beside the tests that use them.

```ts
describe('markForRemoval', () => {
  it('When the item was only pending then it is dropped', () => {
    const changes = [{ id: 'a', label: 'A', action: 'add' as const }]

    const result = markForRemoval(changes, 'a', 'A')

    expect(result).toEqual([])
  })
})
```

## Query and interact like a person

Preference order: role and accessible name, label, text, then test id as last resort. Drive with realistic user events, not by calling handlers. Wait for the expected condition; no fixed sleeps.

```tsx
const user = userEvent.setup()
render(<SearchPanel onSelect={onSelect} />)

await user.type(screen.getByRole('searchbox', { name: /search/i }), 'blue')
await user.click(await screen.findByRole('option', { name: /blue item/i }))

expect(onSelect).toHaveBeenCalledWith(expect.objectContaining({ id: 'blue' }))
```

## Hooks

Render with a fresh provider per test, retries off. Wrap state changes in `act`; await conditions with `waitFor`. Assert on returned values and boundary calls.

```ts
const invalidate = jest.spyOn(queryClient, 'invalidateQueries')
const { result } = renderHook(() => useArchiveItem('scope'), { wrapper })

await act(() => result.current.mutateAsync('item-1'))

expect(ItemService.prototype.archive).toHaveBeenCalledWith('scope', 'item-1')
expect(invalidate).toHaveBeenCalledWith({ queryKey: itemKeys.all('scope') })
```

## Mocking

- Mock at the boundary (service, HTTP, clock, navigation, storage), never the unit under test.
- Module mocks at the top of the file; dynamic mocking inside a test usually does nothing.
- Reset mocks before each test; override per test.
- Restore fake timers, spies and storage afterwards.
- Check cleanup where it matters: listeners removed on unmount.

## Asynchronous behavior

Debounce and delayed placeholders: use fake timers, advance by the delay, assert before and after. Race conditions: resolve requests out of order and assert the latest wins.

## Worked examples

### A data hook: success, failure and guard

```ts
jest.mock('@/lib/services/item-service')
const list = jest.mocked(ItemService.prototype.list)

describe('useItems', () => {
  it('When the service answers then the items are returned', async () => {
    list.mockResolvedValue({ items: [{ id: '1' }], hasNext: false, nextCursor: null })

    const { result } = renderHook(() => useItems({ scopeId: 's', q: '' }), { wrapper })

    await waitFor(() => expect(result.current.data).toHaveLength(1))
  })

  it('When the request fails then the error is exposed', async () => {
    list.mockRejectedValue(new Error('boom'))

    const { result } = renderHook(() => useItems({ scopeId: 's', q: '' }), { wrapper })

    await waitFor(() => expect(result.current.error).toBeTruthy())
  })

  it('When the scope is missing then nothing is requested', () => {
    renderHook(() => useItems({ scopeId: '', q: '' }), { wrapper })

    expect(list).not.toHaveBeenCalled()
  })
})
```

The `wrapper`, `queryClient` and the reset between tests are in the [stack file](../../stacks/react-next.md#tests-jest-or-vitest-testing-library).

### A form: validation, then submit

```tsx
it('When a required field is empty then it is reported and nothing is saved', async () => {
  const user = userEvent.setup()
  const onSave = jest.fn()
  render(<ItemForm onSave={onSave} />)

  await user.click(screen.getByRole('button', { name: /save/i }))

  expect(await screen.findByText(/enter a title/i)).toBeInTheDocument()
  expect(screen.getByRole('textbox', { name: /title/i })).toHaveFocus()
  expect(onSave).not.toHaveBeenCalled()
})
```

Then the valid path (assert the exact payload), the server error on a field, and the second click while pending.

### Delayed placeholder with fake timers

```ts
it('When loading ends before the delay then no placeholder appears', () => {
  jest.useFakeTimers()
  const { result, rerender } = renderHook(({ isLoading }) => useDelayedLoading(isLoading), {
    initialProps: { isLoading: true },
  })

  act(() => jest.advanceTimersByTime(100))
  rerender({ isLoading: false })
  act(() => jest.advanceTimersByTime(500))

  expect(result.current).toBe(false)
  jest.useRealTimers()
})
```

With fake timers and user events, pass the clock to the user setup (`advanceTimers`), or the test hangs.

### Integration

Render the real screen with real hooks, providers and cache; mock only the service. Use it for the few flows where the pieces can disagree: create then see it in the list, change a selection that is persisted, a change arriving from another tab (write storage, then dispatch the `storage` event).

## False positives to reject

| Test | Problem |
|---|---|
| `expect(handler).toBeDefined()` | proves nothing |
| Asserts only that a mock was called, never the effect | passes when the screen is wrong |
| Reimplements the logic in the assertion | copies the bug |
| Tests `useState` or `useMemo` in isolation | tests the library |
| Passes with the feature code removed | not a test |
| Large snapshot | breaks on noise, catches nothing specific |
| Silenced type or lint error | hides a real problem |
| Unused variables, duplicated scenarios | unfinished test |

Check a new test by breaking the code once and watching it fail.

## Running

While working, run only the tests of touched files, one process at a time. The full suite runs once at the end. Report what ran, what failed with its output, and what was not run. Coverage points at untested branches; it is not the goal. A passing test is not visual validation ([design](design.md)).

## Checklist

- [ ] Names read as behavior; groups by behavior
- [ ] Success, failure and empty paths where they apply
- [ ] Mocks at the top, reset between tests, only at the boundary
- [ ] No sleeps, no suppressions, no unused variables, no duplicated scenario
- [ ] Listeners, timers and spies restored or cleaned up
- [ ] Each new test seen failing once
