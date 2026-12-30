# Stack: React and Next.js

Only what is specific to this stack. The rules are in [`references/front/`](../references/front/feature-structure.md). Check the versions and libraries the project actually has before applying a line, and fetch current documentation for library APIs.

## Next.js (App Router)

- Route files stay thin: read parameters, render a feature screen.
- Components are server components by default; add `'use client'` at the lowest node that needs state, effects or browser APIs.
- Default export only where the framework requires it (`page`, `layout`, `loading`, `error`, `not-found`); named exports elsewhere.
- `useSearchParams` needs a `Suspense` boundary above it.
- `NEXT_PUBLIC_` variables ship to the browser: no secrets.
- Middleware or client route protection is navigation help; the server authorizes.
- Do not run a production build while a dev server uses the same output folder.

## React

- Do not copy props or query data into state; derive during render.
- Effects synchronize with the outside world and clean up.
- Memoize what a screen hook returns only where children depend on identity.
- A component folder exposes an `index.ts`.
- A context hook throws when used outside its provider.

## TanStack Query

Service accessor, key factory, one hook per read and write: full code in the skill [`new-api-integration`](../skills/front/new-api-integration/SKILL.md). `select` flattens infinite pages. Optimistic updates: cancel and snapshot in `onMutate`, restore in `onError`, invalidate in `onSettled`.

## React Hook Form and Zod

- `FormProvider` plus shared field components; no raw inputs in product forms.
- `mode: 'onTouched'` validates on blur, then on change.
- `trigger(fields)` validates one step; `setError` for server field errors; `formState.isDirty` for the unsaved-changes guard.
- `z.infer` for types; `.pick()` on the base object, never on the refined one.
- `safeParse` outside the resolver, so bad input does not throw.

In a stepped form, the resolver depends on the step ([steps](../references/front/navigation.md#steps)).

## Delayed loading hook

```ts
export function useDelayedLoading(isLoading: boolean, { delayMs = 200, minVisibleMs = 400 } = {}) {
  const [isVisible, setIsVisible] = useState(false)
  const shownAt = useRef(0)

  useEffect(() => {
    if (isLoading && !isVisible) {
      const timer = setTimeout(() => {
        shownAt.current = Date.now()
        setIsVisible(true)
      }, delayMs)
      return () => clearTimeout(timer)
    }
    if (!isLoading && isVisible) {
      const remaining = Math.max(0, minVisibleMs - (Date.now() - shownAt.current))
      const timer = setTimeout(() => setIsVisible(false), remaining)
      return () => clearTimeout(timer)
    }
  }, [isLoading, isVisible, delayMs, minVisibleMs])

  return isVisible
}
```

## One-shot deep link hook

Shape of the options: `key`, `mode` (`'boolean'` or `'value'`), `legacyKey`, `guard`, `onAllowed` (return `false` to keep the parameter for a later run), `onDenied`, `clear`, `enabled`. Rules in [navigation](../references/front/navigation.md#deep-links).

## Styling (Tailwind CSS)

Project tokens only; variants declared with a helper such as `tailwind-variants`, without a second class-merging system.

```ts
const tag = tv({
  base: 'inline-flex items-center gap-1 rounded-md font-medium',
  variants: {
    tone: { neutral: 'bg-neutral-100', danger: 'bg-red-50 text-red-700' },
    size: { sm: 'px-1.5 py-1 text-xs', md: 'px-2.5 py-2 text-sm' },
  },
  defaultVariants: { tone: 'neutral', size: 'md' },
})

type TagProps = VariantProps<typeof tag> & { className?: string; children: ReactNode }
```

`compoundVariants` for styles that depend on two variants. A plain lookup object is enough for a couple of static variants. Check the classes exist in the config: an unknown token silently does nothing.

## Tests (Jest or Vitest, Testing Library)

The wrapper provides everything the hooks read from context: the cache and whatever `useHttpClient` comes from (here `HttpClientProvider`; use the project's own). The service is mocked, so the client is a stub.

```tsx
jest.mock('@/lib/services/item-service')

const httpClient = {} as HttpClient
let queryClient: QueryClient

beforeEach(() => {
  jest.clearAllMocks()
  queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
})

function wrapper({ children }: { children: ReactNode }) {
  return (
    <HttpClientProvider client={httpClient}>
      <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
    </HttpClientProvider>
  )
}
```

A test file that contains JSX is `.tsx`. With Vitest, use the `vi` equivalents.

`renderHook` for hooks, `userEvent` for interaction, `jest.mock` or `vi.mock` at the top, `jest.requireActual` when mocking part of a library.

## Lint and build

| Problem | Note |
|---|---|
| Module not found only in CI or container | file name casing differs from the import; rename with `git mv` through a temporary name |
| Stale type errors on routes | delete the generated types folder and check again |
| Formatting errors | run the formatter on the file, do not hand-edit |
| Accessibility lint | `eslint-plugin-jsx-a11y` when installed; adding it is a project decision |
| Braces | `curly: ["error", "all"]` |
