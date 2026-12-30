# Data access

Full code for the client, errors, payloads, service and hooks: skill [`new-api-integration`](../../skills/front/new-api-integration/SKILL.md).

Read it before wiring a screen to an API. What the screen shows while it waits or fails is in [state management](state-management.md). Library examples are in [React and Next.js](../../stacks/react-next.md).

## Layers

```text
component -> hook -> service -> HTTP client -> API
```

- One service accessor per domain. It is the only place that constructs the domain service.
- The service builds the request and converts the response into domain types.
- One data unit per read, one per write. Components call those, never the service.
- Contract first: read the real endpoint or its contract. A field the contract lacks does not exist.

## Service

```ts
export class ItemService {
  constructor(private readonly http: HttpClient) {}

  async list(scopeId: string, params?: CursorParams & { name?: string }): Promise<Page<Item>> {
    const response = await this.http.get<ItemPageResponse>(endpoints.listItems(scopeId), { params })
    return {
      items: response.items.map(Item.fromApi),
      hasNext: response.hasNext,
      nextCursor: response.nextCursor,
    }
  }
}
```

| Rule | Why |
|---|---|
| The client is injected, not imported | testable, one auth path |
| Routes come from one endpoint registry | no path strings scattered in services |
| Every response is mapped | screens do not depend on the wire format |
| Method names: `list`, `get`, `create`, `update`, `delete`, or the action's verb | predictable search |

## Types

| Kind | Holds | Rule |
|---|---|---|
| Request | exactly what the API accepts | plain type, no logic |
| Response | exactly what the API returns | plain type, in a separate file from requests |
| Domain | what screens use | mapped by `fromApi`, may carry derived getters |

Convert form values to a request in **one** function (`toUpdateRequest(values)`), not field by field inside a component. It is testable and every caller gets the same conversion. When the API is a partial update, decide explicitly what an omitted field and an empty field mean.

## Query keys

One factory per domain. No loose arrays at call sites.

```ts
export const itemKeys = {
  all: (scopeId: string) => ['items', scopeId] as const,
  list: (scopeId: string, params: { q: string; status: string | null }) =>
    [...itemKeys.all(scopeId), 'list', params] as const,
  detail: (scopeId: string, id: string) => [...itemKeys.all(scopeId), 'detail', id] as const,
}
```

- Tenant or user scope comes first; a missing scope leaks one account's cache into another.
- Parameters go as an object. Positional parameters are how a cache entry splits silently.
- Every input that changes the result is part of the key.

## Reads

- Guard with `enabled` until every required id exists.
- Choose freshness by how fast the data changes (seconds for live lists, minutes for reference data) and say why when it differs from the project default.
- Background polling and refetch-on-focus are costs: turn them on for data that changes under the person, not by habit.
- Derive values at the query boundary (select or mapper), not again in each consumer.
- Keep previous results visible while the next parameters load.

## Lists

| Volume | Approach |
|---|---|
| Known and small | single query |
| Unknown or growing | cursor pagination with infinite query |
| Needs page jumps or totals | page-based, with the total from the server |

Cursor flow: first call without cursor; the response returns `items`, `hasNext`, `nextCursor`; the next call sends it; stop when `hasNext` is false. Flatten pages once, in the hook. Do not request the next page while one is in flight:

```ts
if (!hasNextPage || isFetchingNextPage) {
  return
}
fetchNextPage()
```

Filtering only the loaded pages in the client gives wrong "no results". Send filters to the server, or state that the filter covers loaded items only.

## Writes

1. One mutation per write, with typed variables.
2. On success or settle, invalidate through the factory **everything** the write makes stale: the list, the detail, counters, and other screens that embed the record.
3. Block double submit while pending.
4. Errors are mapped from API codes to user messages in one place per domain; hooks do not improvise their own text.
5. Optimistic updates only where failure is rare and easy to show: snapshot, apply, roll back on error, reconcile when settled. Never for money or anything the person must be sure happened.

When one save makes several calls, order them so a partial failure is safe (removals before additions), and report what succeeded.

## Realtime

- Events are applied by pure functions `(cache, event) => cache`, tested without UI.
- The subscription unit only connects, dispatches and reports status.
- Events are mapped to domain types like any response.
- On reconnect, refetch what is visible and mark the rest stale; assume events were missed.

## Permissions

The front end hides or disables what the person cannot do, for clarity only. The server enforces it. A refused request is a normal state with its own message, never an empty list.

## Common mistakes

| Symptom | Cause |
|---|---|
| Refetch on every render | unstable key or parameter object rebuilt with changing values such as the current time |
| Screen stale after saving | missing invalidation |
| Another tenant's data flashes | scope missing from the key |
| "Cannot read property of undefined" | raw payload used, or optional field not mapped |
| Filter returns too little | client-side filter over one page |
| Search hammers the API | request driven by the undebounced value |

## Checklist

- [ ] Endpoint and fields confirmed in the contract
- [ ] Service maps request and response; no raw payload reaches a screen
- [ ] Key from the factory, scope first, all inputs included
- [ ] `enabled` guards required ids
- [ ] Every write invalidates what it makes stale and handles its error
- [ ] Pagination chosen on purpose
- [ ] Service mapping and hooks tested ([testing](testing.md))
