# Steps, tabs and deep links

Read it before building a stepped flow, a tabbed view, or an address that opens something.

## Choose

| Need | Use |
|---|---|
| Views of the same object, any order | tabs |
| Ordered stages where later ones depend on earlier ones | steps |
| Short action, independent fields | one page with groups |
| Different destinations | navigation links |

Do not split a short form into thin steps to show progress.

## Steps

Validate each step with a resolver for that step. A single full schema does not work: fields of later steps are still invalid, and cross-field rules (`superRefine`) can be skipped while any field fails the base shape. Schemas are the ones in [forms and modals](forms-and-modals.md#schema). A full example with one file per step: skill [`new-api-integration`](../../skills/front/new-api-integration/SKILL.md#step-by-step-a-form-with-steps).

```tsx
const steps = [
  { title: 'Details', fields: ['title'], schema: detailsStepSchema, render: <DetailsStep /> },
  { title: 'Schedule', fields: ['start', 'end'], schema: bookingSchema, render: <ScheduleStep /> },
  { title: 'Done', fields: [], schema: bookingSchema, render: <SuccessStep /> },
] as const
const submitIndex = steps.length - 2 // last step with fields

function useBookingSteps(save: (values: BookingForm) => Promise<void>) {
  const [index, setIndex] = useState(0)
  const resolver = useCallback<Resolver<BookingForm>>(
    // step schemas check a subset; only the full one feeds the submit
    (values, context, options) =>
      zodResolver(steps[index].schema as typeof bookingSchema)(values, context, options),
    [index],
  )
  const form = useForm<BookingForm>({
    resolver,
    mode: 'onTouched',
    defaultValues: { title: '', start: '', end: '' },
  })

  async function next() {
    if (index < submitIndex) {
      const isValid = await form.trigger([...steps[index].fields], { shouldFocus: true })
      if (isValid) {
        setIndex(index + 1)
      }
      return
    }
    await form.handleSubmit(async (values) => {
      try {
        await save(values)
        setIndex(index + 1)
      } catch {
        form.setError('root', { message: 'Could not save. Try again.' })
      }
    })()
  }

  return { form, index, next }
}
```

The success step is reached only after `save` resolves. The last input step uses the full schema, so it submits every field; an intermediate step with its own cross-field rule needs a refined schema of its own.

- Each step is its own component with a title; advancing validates only that step, the final action validates the whole schema.
- Checks beyond the schema (async or business) are a guard per step returning a boolean.
- First step: secondary button cancels. Later steps: it goes back. Success step: only the closing button.
- The final button names the action ("Create"), not "Next".
- Back keeps what was typed. Do not skip steps programmatically without showing why.
- A failed final submit stays on the last step with the error; it does not reset.
- A server error on a field from an earlier step takes the person to that step.
- Reset step and form together after closing.

## Tabs

```tsx
const tabs = [
  { id: 'summary', label: 'Summary', content: <SummaryTab /> },
  { id: 'history', label: 'History', content: <HistoryTab />, isVisible: canSeeHistory },
]
```

| Tabs on | Active tab lives in |
|---|---|
| A page | the address (omit the parameter for the default tab; replace without scrolling) |
| An overlay | local state |
| A form split in sections | local state, one form provider around all tabs |

- Stable semantic ids, not indexes.
- A tab without permission is not shown, and a direct link to it falls back to a valid tab.
- Counters only when they change a decision.
- A disabled tab says why.
- Heavy tab content may load lazily with its own placeholder.
- In a tabbed form, a validation error in a hidden tab switches to it or marks it.
- Use a tab bar alone when the content is rendered elsewhere (routes); a tab view when it owns the content.

## Deep links

A query parameter that opens an overlay is a **one-shot trigger**, not continuous state.

1. Wait until the session and permissions are loaded.
2. Check permission; if denied, tell the person and remove the parameter.
3. If the target comes from a list that is still loading, do not consume the parameter yet.
4. When data has arrived, open the target, or say it was not found.
5. Remove every parameter of the flow from the address.

```ts
onAllowed: (id) => {
  const target = items.find((item) => item.id === id)
  if (!target) {
    if (isLoading) {
      return false
    }
    notifyNotFound()
    return true
  }
  open(target)
  return true
}
```

Returning `false` means "not consumed, run again when data changes". Consuming on the first pass with an empty list is the classic bug. Never wait with a timer. Keep old parameter names working when you rename one, and keep the names used by link writers and link readers identical.

## Breadcrumbs and back

The breadcrumb reflects the active page tab. Browser back should leave a page or tab, not reopen a closed overlay.

## Tests

Cover: advancing with invalid fields, the save call and a failed save before the success step, back keeps values, permission hides a tab and its direct link, link consumed once, link waiting for data, link to a missing record.
