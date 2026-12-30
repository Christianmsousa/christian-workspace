---
name: new-api-integration
description: Integrate a front-end screen with an API endpoint - endpoint registry, encapsulated HTTP client, API error, payloads, domain class, service, query keys, one hook per read and write, error messages, tests. Use when a screen needs a new endpoint, service or data hook.
---

# New API integration (front end)

The full standard is here. Open the closest existing integration first and copy its shape; its conventions beat this file. Loading, empty and error states of the screen: [`data-and-states`](../../../references/front/data-and-states.md).

> **The code here is an example, not the project.** Names, classes and paths are invented. Do not search for them: find the matching module of the project and use its names.
>
> Paths say **where each piece goes** (layer and folder), not what already exists. If the module has no such folder, create it in that layer.

## Rules never broken

- A screen imports hooks and domain classes. Never the HTTP client, a service, a payload or a route string.
- Routes live in one registry. HTTP goes through one client; `axios` (or `fetch`) appears only there.
- Every failure leaves the client as `ApiError`.
- Every response becomes a domain class; every request is built from the form values in one place.

## Who knows what

```text
component -> hook -> service -> HttpClient -> API
form      -> schema -> request
```

| Piece | Knows | Hides from the layer above |
|---|---|---|
| Endpoint registry | paths and whether they need a session | URL strings |
| `HttpClient` | axios, token, renewal, error body | the transport |
| Service | endpoint, payloads, mapping | the wire format |
| Hook | cache, keys, invalidation | the service |
| Component | domain class and hook result | everything below |

## Step 0 — Confirm the contract

Method, path, parameters, request, response, pagination, error codes and permission. A field the contract lacks does not exist.

## Step 1 — Layout

```text
src/lib/api/
  client/
    endpoints.ts
    apiError.ts
    httpClient.ts
    useHttpClient.ts
  pagination/
    cursorPagination.ts
  orders/
    payload/
      OrderResponse.ts
      CancelOrderRequest.ts
    domain/
      Order.ts
    orderService.ts

src/lib/hooks/pagination/
  useCursorList.ts

src/lib/hooks/orders/
  useOrderService.ts
  orderQueryKeys.ts
  orderErrors.ts
  useOrderList.ts
  useOrder.ts
  useCancelOrder.ts

src/lib/schemas/orders/
  cancelOrderSchema.ts
```

`client/` is written once per project. A new integration adds a domain folder on each side.

## Step 2 — Endpoint registry

`src/lib/api/client/endpoints.ts`:

```ts
export interface Endpoint {
  path: string
  requiresAuth: boolean
}

export const Endpoints = {
  LIST_ORDERS: { path: 'api/v1/companies/:companyId/orders', requiresAuth: true },
  GET_ORDER: { path: 'api/v1/companies/:companyId/orders/:orderId', requiresAuth: true },
  CANCEL_ORDER: { path: 'api/v1/companies/:companyId/orders/:orderId/cancel', requiresAuth: true },
} as const satisfies Record<string, Endpoint>

export function pathOf(endpoint: Endpoint, params: Record<string, string>): string {
  return endpoint.path.replace(/:(\w+)/g, (_, name: string) => {
    const value = params[name]
    if (!value) {
      throw new Error(`Missing path parameter ${name} in ${endpoint.path}`)
    }
    return encodeURIComponent(value)
  })
}
```

## Step 3 — API error

The back end answers one body for every failure: `{ code, description, errors[] }`.

`src/lib/api/client/apiError.ts`:

```ts
export interface ApiFieldError {
  field: string
  message: string
}

export interface ApiErrorBody {
  code?: string
  description?: string
  errors?: ApiFieldError[]
}

export class ApiError extends Error {
  constructor(
    readonly status: number | null,
    readonly code: string,
    readonly description: string,
    readonly errors: ApiFieldError[] = [],
  ) {
    super(description)
    this.name = 'ApiError'
  }

  static fromBody(status: number, body: ApiErrorBody | undefined): ApiError {
    return new ApiError(status, body?.code ?? String(status), body?.description ?? '', body?.errors ?? [])
  }

  static network(): ApiError {
    return new ApiError(null, 'NETWORK_ERROR', '')
  }

  get isPartnerFailure(): boolean {
    return this.status === 424
  }

  fieldMessage(field: string): string | null {
    return this.errors.find((error) => error.field === field)?.message ?? null
  }
}
```

## Step 4 — HTTP client

Written once. The axios instance is private: nobody adds a header or an interceptor from outside.

`src/lib/api/client/httpClient.ts`:

```ts
import axios, { AxiosError, AxiosInstance } from 'axios'
import { ApiError, ApiErrorBody } from './apiError'
import { Endpoint, pathOf } from './endpoints'

export interface Session {
  accessToken(): string | null
  renew(): Promise<boolean>
  end(): void
}

interface RequestOptions {
  path?: Record<string, string>
  query?: object
  body?: unknown
  headers?: Record<string, string>
}

export class HttpClient {
  private readonly api: AxiosInstance
  private renewal: Promise<boolean> | null = null

  constructor(
    baseURL: string,
    private readonly session: Session,
  ) {
    this.api = axios.create({ baseURL, timeout: 15_000 })
  }

  get<T>(endpoint: Endpoint, options?: RequestOptions): Promise<T> {
    return this.send<T>('GET', endpoint, options)
  }

  post<T>(endpoint: Endpoint, options?: RequestOptions): Promise<T> {
    return this.send<T>('POST', endpoint, options)
  }

  put<T>(endpoint: Endpoint, options?: RequestOptions): Promise<T> {
    return this.send<T>('PUT', endpoint, options)
  }

  delete<T>(endpoint: Endpoint, options?: RequestOptions): Promise<T> {
    return this.send<T>('DELETE', endpoint, options)
  }

  private async send<T>(
    method: string,
    endpoint: Endpoint,
    options: RequestOptions = {},
    isRetry = false,
  ): Promise<T> {
    try {
      const token = endpoint.requiresAuth ? this.session.accessToken() : null
      const response = await this.api.request<T>({
        method,
        url: pathOf(endpoint, options.path ?? {}),
        params: options.query,
        data: options.body,
        headers: { ...options.headers, ...(token && { Authorization: `Bearer ${token}` }) },
      })
      return response.data
    } catch (error) {
      if (!(error instanceof AxiosError)) {
        throw error
      }
      if (!error.response) {
        throw ApiError.network()
      }
      if (error.response.status === 401 && endpoint.requiresAuth) {
        if (!isRetry && (await this.renewOnce())) {
          return this.send<T>(method, endpoint, options, true)
        }
        this.session.end()
      }
      throw ApiError.fromBody(error.response.status, error.response.data as ApiErrorBody)
    }
  }

  /** Requests that fail together wait for the same renewal. */
  private renewOnce(): Promise<boolean> {
    this.renewal ??= this.session.renew().finally(() => {
      this.renewal = null
    })
    return this.renewal
  }
}
```

`src/lib/api/client/useHttpClient.ts`:

```ts
import { createContext, useContext } from 'react'
import { HttpClient } from './httpClient'

export const HttpClientContext = createContext<HttpClient | null>(null)

export function useHttpClient(): HttpClient {
  const client = useContext(HttpClientContext)
  if (!client) {
    throw new Error('useHttpClient must be used inside HttpClientContext')
  }
  return client
}
```

## Step 5 — Schema

The schema is the only description of the form: validation, messages and the values type all come from it. No separate `interface` for the same fields.

`src/lib/schemas/orders/cancelOrderSchema.ts`:

```ts
import { z } from 'zod'

export enum CancelReason {
  CUSTOMER_GAVE_UP = 'CUSTOMER_GAVE_UP',
  OUT_OF_STOCK = 'OUT_OF_STOCK',
  OTHER = 'OTHER',
}

export const CANCEL_REASON_LABEL: Record<CancelReason, string> = {
  [CancelReason.CUSTOMER_GAVE_UP]: 'Customer gave up',
  [CancelReason.OUT_OF_STOCK]: 'Out of stock',
  [CancelReason.OTHER]: 'Other',
}

export const cancelOrderSchema = z
  .object({
    reason: z.nativeEnum(CancelReason, { message: 'Choose a reason' }),
    note: z.string().trim().max(200, 'At most 200 characters'),
  })
  .superRefine((values, context) => {
    if (values.reason === CancelReason.OTHER && !values.note) {
      context.addIssue({ code: 'custom', path: ['note'], message: 'Describe the reason' })
    }
  })

export type CancelOrderValues = z.infer<typeof cancelOrderSchema>
```

The form hook of the overlay uses it, and shows the field errors the API answers:

`src/pages/orders/cancel-order-modal/hook/useCancelOrderForm.ts`:

```ts
import { zodResolver } from '@hookform/resolvers/zod'
import { useForm } from 'react-hook-form'
import { ApiError } from '@/lib/api/client/apiError'
import { CancelOrderValues, cancelOrderSchema } from '@/lib/schemas/orders/cancelOrderSchema'

export function useCancelOrderForm(onConfirm: (values: CancelOrderValues) => Promise<void>) {
  const form = useForm<CancelOrderValues>({
    resolver: zodResolver(cancelOrderSchema),
    mode: 'onTouched',
    defaultValues: { note: '' },
  })

  const submit = form.handleSubmit(async (values) => {
    try {
      await onConfirm(values)
    } catch (error) {
      if (!(error instanceof ApiError)) {
        throw error
      }
      for (const name of ['reason', 'note'] as const) {
        const message = error.fieldMessage(name)
        if (message) {
          form.setError(name, { message })
        }
      }
    }
  })

  return { form, submit }
}
```

### Step by step: a form with steps

Each step validates only its own fields; the full schema validates everything on submit.

```text
src/lib/schemas/orders/create/
  createOrderSchema.ts          base (all fields, once) and full (cross-field rules)
  createOrderStep1Schema.ts     base.pick
  createOrderStep2Schema.ts     base.pick
```

`src/lib/schemas/orders/create/createOrderSchema.ts`:

```ts
import { z } from 'zod'

export const createOrderBaseSchema = z.object({
  customerName: z.string().trim().min(2, 'Enter the customer name'),
  document: z.string().trim().optional(),
  deliveryType: z.enum(['PICKUP', 'DELIVERY'], { message: 'Choose how to hand over' }),
  address: z.string().trim().optional(),
})

export const createOrderSchema = createOrderBaseSchema.superRefine((values, context) => {
  if (values.deliveryType === 'DELIVERY' && !values.address) {
    context.addIssue({ code: 'custom', path: ['address'], message: 'Enter the address' })
  }
})

export type CreateOrderValues = z.infer<typeof createOrderSchema>
```

`src/lib/schemas/orders/create/createOrderStep1Schema.ts`:

```ts
import { createOrderBaseSchema } from './createOrderSchema'

export const createOrderStep1Schema = createOrderBaseSchema.pick({ customerName: true, document: true })
```

`src/lib/schemas/orders/create/createOrderStep2Schema.ts`:

```ts
import { createOrderBaseSchema } from './createOrderSchema'

export const createOrderStep2Schema = createOrderBaseSchema.pick({ deliveryType: true, address: true })
```

`src/pages/orders/create-order-modal/hook/useCreateOrderSteps.ts`:

```ts
import { zodResolver } from '@hookform/resolvers/zod'
import { useCallback, useState } from 'react'
import { Resolver, useForm } from 'react-hook-form'
import { CreateOrderValues, createOrderSchema } from '@/lib/schemas/orders/create/createOrderSchema'
import { createOrderStep1Schema } from '@/lib/schemas/orders/create/createOrderStep1Schema'

const STEP_FIELDS = [
  ['customerName', 'document'],
  ['deliveryType', 'address'],
] as const

export function useCreateOrderSteps(save: (values: CreateOrderValues) => Promise<void>) {
  const [step, setStep] = useState(0)
  const lastStep = STEP_FIELDS.length - 1

  // the last step uses the full schema: it has the cross-field rules and keeps every value
  const resolver = useCallback<Resolver<CreateOrderValues>>(
    (values, context, options) => {
      const schema = step === lastStep ? createOrderSchema : createOrderStep1Schema
      return zodResolver(schema as typeof createOrderSchema)(values, context, options)
    },
    [step, lastStep],
  )

  const form = useForm<CreateOrderValues>({
    resolver,
    mode: 'onTouched',
    defaultValues: { customerName: '', document: '', address: '' },
  })

  async function next() {
    if (step === lastStep) {
      await form.handleSubmit(save)()
      return
    }
    if (await form.trigger([...STEP_FIELDS[step]], { shouldFocus: true })) {
      setStep(step + 1)
    }
  }

  function back() {
    setStep((current) => Math.max(current - 1, 0))
  }

  function reset() {
    form.reset()
    setStep(0)
  }

  return { form, step, isLastStep: step === lastStep, next, back, reset }
}
```

With three or more steps, keep one schema per step in a list and pick it by index; the step 2 schema is the one to use in a middle step.

| Rule | Why |
|---|---|
| Fields are declared once, in the base | step schemas cannot drift |
| `.pick()` on the base, never on the refined schema | the refined one has no subset (Zod 3) or throws (Zod 4) |
| Cross-field rules only in the full schema, or in the step that owns both fields | |
| The form type is the full one | values of other steps are kept |
| "Next" validates with `trigger` on the step fields | no errors on fields not reached |

## Step 6 — Payloads and domain

Payloads are the wire format, one file each for request and response. They are used only by the service and the domain class.

`src/lib/api/orders/payload/OrderResponse.ts`:

```ts
export interface OrderResponse {
  id: string
  customer_name: string
  status: 'open' | 'cancelled'
  total_cents: number
  created_at: string
}

```

`src/lib/api/orders/payload/CancelOrderRequest.ts`:

```ts
import { CancelOrderValues } from '@/lib/schemas/orders/cancelOrderSchema'

export class CancelOrderRequest {
  private constructor(
    readonly reason: string,
    readonly note?: string,
  ) {}

  static fromSchema(values: CancelOrderValues): CancelOrderRequest {
    return new CancelOrderRequest(values.reason, values.note || undefined)
  }
}
```

The domain class is what screens use. Questions about its own data are its methods, so components do not repeat `if`s.

`src/lib/api/orders/domain/Order.ts`:

```ts
import { OrderResponse } from '../payload/OrderResponse'

export enum OrderStatus {
  OPEN = 'open',
  CANCELLED = 'cancelled',
}

export class Order {
  private constructor(
    readonly id: string,
    readonly customerName: string,
    readonly status: OrderStatus,
    readonly totalCents: number,
    readonly createdAt: Date,
  ) {}

  static fromApi(response: OrderResponse): Order {
    return new Order(
      response.id,
      response.customer_name,
      response.status as OrderStatus,
      response.total_cents,
      new Date(response.created_at),
    )
  }

  get canBeCancelled(): boolean {
    return this.status === OrderStatus.OPEN
  }
}
```

### Pagination

Written once. Every list uses these types; no list redeclares `has_next` or `next_cursor`.

`src/lib/api/pagination/cursorPagination.ts`:

```ts
export const PAGE_SIZE = 20

/** Wire format of the request. */
export interface CursorParams {
  cursor?: string
  page_size: number
}

/** Wire format of the response. */
export interface CursorResponse<T> {
  items: T[]
  has_next: boolean
  next_cursor: string | null
}

/** What hooks and screens use. */
export interface Page<T> {
  items: T[]
  nextCursor: string | null
}

export function cursorParams(cursor: string | null, pageSize = PAGE_SIZE): CursorParams {
  return { cursor: cursor ?? undefined, page_size: pageSize }
}

export function toPage<TResponse, TItem>(
  response: CursorResponse<TResponse>,
  map: (item: TResponse) => TItem,
): Page<TItem> {
  return {
    items: response.items.map((item) => map(item)),
    nextCursor: response.has_next ? response.next_cursor : null,
  }
}
```

`src/lib/hooks/pagination/useCursorList.ts`:

```ts
import { keepPreviousData, QueryKey, useInfiniteQuery } from '@tanstack/react-query'
import { Page } from '@/lib/api/pagination/cursorPagination'

interface CursorListOptions<T> {
  queryKey: QueryKey
  fetchPage: (cursor: string | null) => Promise<Page<T>>
  enabled?: boolean
}

export function useCursorList<T>({ queryKey, fetchPage, enabled = true }: CursorListOptions<T>) {
  const query = useInfiniteQuery({
    queryKey,
    queryFn: ({ pageParam }) => fetchPage(pageParam),
    initialPageParam: null as string | null,
    getNextPageParam: (lastPage) => lastPage.nextCursor,
    select: (data) => data.pages.flatMap((page) => page.items),
    placeholderData: keepPreviousData,
    enabled,
  })

  function loadMore() {
    if (query.hasNextPage && !query.isFetchingNextPage) {
      void query.fetchNextPage()
    }
  }

  return { ...query, items: query.data ?? [], loadMore }
}
```

Filters go to the server and into the query key: a new filter starts again from the first page. Page numbers with a total are used only when the screen needs to jump between pages.

## Step 7 — Service

`src/lib/api/orders/orderService.ts`:

```ts
import { Endpoints } from '../client/endpoints'
import { HttpClient } from '../client/httpClient'
import { CursorResponse, Page, cursorParams, toPage } from '../pagination/cursorPagination'
import { Order } from './domain/Order'
import { CancelOrderRequest } from './payload/CancelOrderRequest'
import { OrderResponse } from './payload/OrderResponse'

export interface OrderFilters {
  name?: string
  status?: string
}

export class OrderService {
  constructor(private readonly http: HttpClient) {}

  async listOrders(companyId: string, filters: OrderFilters, cursor: string | null): Promise<Page<Order>> {
    const response = await this.http.get<CursorResponse<OrderResponse>>(Endpoints.LIST_ORDERS, {
      path: { companyId },
      query: { ...filters, ...cursorParams(cursor) },
    })
    return toPage(response, Order.fromApi)
  }

  async getOrder(companyId: string, orderId: string): Promise<Order> {
    const response = await this.http.get<OrderResponse>(Endpoints.GET_ORDER, {
      path: { companyId, orderId },
    })
    return Order.fromApi(response)
  }

  async cancelOrder(companyId: string, orderId: string, request: CancelOrderRequest, key: string): Promise<void> {
    await this.http.post<void>(Endpoints.CANCEL_ORDER, {
      path: { companyId, orderId },
      body: request,
      headers: { 'Idempotency-Key': key },
    })
  }
}
```

## Step 8 — Hooks

`new OrderService` appears only here.

`src/lib/hooks/orders/useOrderService.ts`:

```ts
import { useMemo } from 'react'
import { useHttpClient } from '@/lib/api/client/useHttpClient'
import { OrderService } from '@/lib/api/orders/orderService'

export function useOrderService(): OrderService {
  const http = useHttpClient()
  return useMemo(() => new OrderService(http), [http])
}
```

`src/lib/hooks/orders/orderQueryKeys.ts`:

```ts
import { OrderFilters } from '@/lib/api/orders/orderService'

export const orderKeys = {
  all: (companyId: string) => ['orders', companyId] as const,
  list: (companyId: string, filters: OrderFilters) => [...orderKeys.all(companyId), 'list', filters] as const,
  detail: (companyId: string, orderId: string) => [...orderKeys.all(companyId), 'detail', orderId] as const,
}
```

`src/lib/hooks/orders/useOrderList.ts`:

```ts
import { OrderFilters } from '@/lib/api/orders/orderService'
import { useCursorList } from '../pagination/useCursorList'
import { orderKeys } from './orderQueryKeys'
import { useOrderService } from './useOrderService'

export function useOrderList(companyId: string, filters: OrderFilters) {
  const service = useOrderService()
  return useCursorList({
    queryKey: orderKeys.list(companyId, filters),
    fetchPage: (cursor) => service.listOrders(companyId, filters, cursor),
    enabled: Boolean(companyId),
  })
}
```

`src/lib/hooks/orders/useOrder.ts`:

```ts
import { useQuery } from '@tanstack/react-query'
import { orderKeys } from './orderQueryKeys'
import { useOrderService } from './useOrderService'

export function useOrder(companyId: string, orderId: string | null) {
  const service = useOrderService()
  return useQuery({
    queryKey: orderKeys.detail(companyId, orderId ?? ''),
    queryFn: () => service.getOrder(companyId, orderId ?? ''),
    enabled: Boolean(companyId && orderId),
  })
}
```

`src/lib/hooks/orders/useCancelOrder.ts`:

```ts
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { CancelOrderRequest } from '@/lib/api/orders/payload/CancelOrderRequest'
import { CancelOrderValues } from '@/lib/schemas/orders/cancelOrderSchema'
import { orderKeys } from './orderQueryKeys'
import { useOrderService } from './useOrderService'

interface CancelOrderVariables {
  orderId: string
  values: CancelOrderValues
  idempotencyKey: string
}

export function useCancelOrder(companyId: string) {
  const service = useOrderService()
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: ({ orderId, values, idempotencyKey }: CancelOrderVariables) =>
      service.cancelOrder(companyId, orderId, CancelOrderRequest.fromSchema(values), idempotencyKey),
    onSettled: () => queryClient.invalidateQueries({ queryKey: orderKeys.all(companyId) }),
  })
}
```

The screen creates the idempotency key once per intention (when the dialog opens), so a second click or a retry sends the same one.

## Step 9 — Error messages

One place per domain turns codes into text in the product's language. Components do not write their own.

`src/lib/hooks/orders/orderErrors.ts`:

```ts
import { ApiError } from '@/lib/api/client/apiError'

const MESSAGES: Record<string, string> = {
  ORDER_ALREADY_SHIPPED: 'This order was already shipped.',
  NETWORK_ERROR: 'No connection. Check your network and try again.',
}

export function orderErrorMessage(error: unknown): string {
  if (!(error instanceof ApiError)) {
    return 'Something went wrong.'
  }
  if (error.isPartnerFailure) {
    return 'A partner service did not answer. Try again in a moment.'
  }
  return MESSAGES[error.code] ?? 'Could not complete the action.'
}
```

| Status | Screen |
|---|---|
| 400, 422 with `errors[]` | message on each field (`error.fieldMessage(name)`) |
| 401 | handled by the client |
| 403 | says access is missing; never an empty list |
| 404 | says the record is gone, offers to go back |
| 409 | refetch, then explain what changed |
| 424 | a partner failed; do not claim the action failed, check its state |
| 500, network | retry button |

## Step 10 — The screen

The screen logic holds what is open and what is being filtered; the component only renders.

`src/pages/orders/hook/useOrdersScreen.ts`:

```ts
import { useState } from 'react'
import { useCancelOrder } from '@/lib/hooks/orders/useCancelOrder'
import { orderErrorMessage } from '@/lib/hooks/orders/orderErrors'
import { useOrderList } from '@/lib/hooks/orders/useOrderList'
import { CancelOrderValues } from '@/lib/schemas/orders/cancelOrderSchema'

export function useOrdersScreen(companyId: string) {
  const [search, setSearch] = useState('')
  const [cancelling, setCancelling] = useState<{ orderId: string; key: string } | null>(null)
  const list = useOrderList(companyId, { name: search || undefined })
  const cancel = useCancelOrder(companyId)

  function askToCancel(orderId: string) {
    cancel.reset()
    setCancelling({ orderId, key: crypto.randomUUID() })
  }

  async function confirmCancel(values: CancelOrderValues) {
    if (!cancelling || cancel.isPending) {
      return
    }
    await cancel.mutateAsync({ orderId: cancelling.orderId, values, idempotencyKey: cancelling.key })
    setCancelling(null)
  }

  return {
    search,
    setSearch,
    list,
    cancelling,
    askToCancel,
    confirmCancel,
    isCancelling: cancel.isPending,
    cancelError: cancel.error ? orderErrorMessage(cancel.error) : null,
  }
}
```

`src/pages/orders/components/OrderRows.tsx`:

```tsx
import { Order } from '@/lib/api/orders/domain/Order'

interface OrderRowsProps {
  orders: Order[]
  onCancel: (orderId: string) => void
  className?: string
}

export function OrderRows({ orders, onCancel, className = '' }: OrderRowsProps) {
  return (
    <ul className={className}>
      {orders.map((order) => (
        <li key={order.id}>
          <span>{order.customerName}</span>
          {order.canBeCancelled && (
            <button type="button" onClick={() => onCancel(order.id)}>
              Cancel
            </button>
          )}
        </li>
      ))}
    </ul>
  )
}
```

Use the project's own button, list and state components in place of the raw elements.

## Step 11 — Tests

- Schema: each rule, passing and failing.
- Domain and request: `fromApi` and `fromSchema`, with optional and empty values.
- Service: client mocked; endpoint, parameters and mapping.
- Hooks: keys, `enabled`, invalidation after a write.
- Error messages: a known code, an unknown code, a 424.

`src/lib/api/orders/__tests__/orderService.test.ts`:

```ts
import { Endpoints } from '../../client/endpoints'
import { HttpClient } from '../../client/httpClient'
import { OrderService } from '../orderService'

it('When the list has no next page then the cursor is null', async () => {
  const get = jest.fn().mockResolvedValue({ items: [], has_next: false, next_cursor: 'ignored' })
  const service = new OrderService({ get } as unknown as HttpClient)

  const page = await service.listOrders('c1', {}, null)

  expect(page.nextCursor).toBeNull()
  expect(get).toHaveBeenCalledWith(Endpoints.LIST_ORDERS, {
    path: { companyId: 'c1' },
    query: { cursor: undefined, page_size: 20 },
  })
})
```

Conventions: [`write-tests`](../write-tests/SKILL.md).

## Common mistakes

| Mistake | Fix |
|---|---|
| Component builds a URL or calls the client | hook and service |
| Payload type used in a component | map to the domain class |
| `try/catch` reading `error.response.data` in a screen | the client throws `ApiError` |
| Request assembled field by field in the component | `fromSchema` |
| Loose array as query key | the key factory, scope first |

## Checklist

- [ ] Contract confirmed
- [ ] Endpoint in the registry
- [ ] Schema with messages; values type from `z.infer`
- [ ] Request and response payloads, domain class with `fromApi`
- [ ] Service is the only user of the endpoint and payloads
- [ ] Key factory, one hook per read and write, invalidation
- [ ] Error messages for the known codes and for 424
- [ ] Loading, empty, error and no-permission states on the screen
- [ ] Tests green, type check passes
