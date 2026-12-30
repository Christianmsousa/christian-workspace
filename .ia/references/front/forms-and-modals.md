# Forms and modals

Read it before building a form, dialog or drawer. Steps, tabs and links that open overlays are in [navigation](navigation.md).

## Schema

- One schema per form is the source of truth; the form type is derived from it, never written twice.
- Field rules live on the field. Cross-field rules are added on top of a base schema, so subsets can still be taken from the base.
- Step schemas are subsets of the base, not copies.
- Schemas check shape and simple rules. No network calls or business lookups inside them.
- Client validation helps the person. The server validates everything again.

```ts
export const bookingBaseSchema = z.object({
  title: z.string().min(1, 'Enter a title'),
  start: z.string().min(1, 'Choose a start'),
  end: z.string().min(1, 'Choose an end'),
})

export const bookingSchema = bookingBaseSchema.superRefine((data, context) => {
  if (data.end <= data.start) {
    context.addIssue({ code: 'custom', path: ['end'], message: 'End must be after start' })
  }
})

export const detailsStepSchema = bookingBaseSchema.pick({ title: true })
export type BookingForm = z.infer<typeof bookingSchema>
```

Take subsets from the base in every version. Zod 3: the refined schema is a `ZodEffects` and has no `.pick`. Zod 4: it is still an object schema, so the call type-checks, and current releases throw at runtime (some early 4.0 releases do not).

| Mistake | Consequence |
|---|---|
| Taking a subset of the refined schema | missing in Zod 3, throws in Zod 4 |
| Redeclaring a field in a step schema | the two drift and the full submit rejects what a step accepted |
| Single-field rule in the cross-field refinement | error appears late |
| Hand-written form type | silently outdated |
| Reusing the create schema for edit unchanged | edit needs ids, different required fields, maybe partial |

## When to validate

- Validate a field on blur. Once it shows an error, revalidate as the person types, so it clears at once.
- No errors on fields not yet reached.
- On submit or "next", validate what is in scope and focus the first invalid field.
- A server error that belongs to a field is shown on that field.
- Strictly formatted values (codes, postcodes) may validate as soon as they reach full length.

## Fields

- Every field has a persistent visible label. A placeholder may only show format.
- Use the input for the type (money, quantity, date, phone) with mask, prefix or suffix. Look for an existing typed input before writing a mask.
- Never block paste. Normalize what was pasted (spaces, punctuation, separators).
- Set `autocomplete` on personal-data fields.
- Dates: typing is always accepted; a calendar is an aid, never the only way.
- A field with a server-enforced maximum shows `current/max` next to the label. The limit comes from the server contract, not from a guess.
- Help goes behind an info icon next to the label; no loose helper sentence under a field. The error stays visible under it and says how to fix.
- Do not ask again for data already given in the same flow.
- Disclosure hides only optional things; a section containing an error opens.

## Numbers, masks and adornments

- Reuse the project's typed inputs; a new mask is almost always a duplicate.
- Money, quantity and decimal are different inputs, each with its own precision.
- Accept what people type or paste (with or without separators and symbols) and normalize it. Rejecting a pasted amount is a defect.
- Keep the stored value apart from the displayed one: the form holds the normalized value, the mask formats it.
- Empty is not zero.
- Numbers that line up in a column are right-aligned with tabular digits.
- A unit, currency symbol or domain suffix sits inside the field as static text, not in the label or placeholder.
- An interactive adornment (clear, reveal, picker trigger) is a button with an accessible name and a legal target, and it leaves enough room to type.

## Layout

- One column for the completion path; two only for short, closely related fields.
- Group in conversational order, tighter inside a group than between groups.
- A dependent field appears below the control that governs it.
- A wide screen is not a reason to stretch a form.

## Inline editing

Use only where a failed save is cheap. Show the affordance without hover, make edit mode unmistakable, commit the same way everywhere, and let Escape abandon.

## Modal or drawer

| Surface | For |
|---|---|
| Centered dialog | confirmation, short form |
| Side drawer | view and edit of a record beside its list, dense content |
| Full page | long task that needs the screen or its own address |

## Shell and logic

The shell renders. Its logic unit holds the form, mode, handlers and pending state.

```tsx
export function ItemModal(props: ItemModalProps) {
  const { form, mode, isSaving, startEdit, submit, requestClose } = useItemModal(props)

  return (
    <Modal isOpen={props.isOpen} onClose={requestClose}>
      <Modal.Header title="Item" action={mode === 'view' && props.canEdit ? <EditButton onClick={startEdit} /> : null} />
      <Modal.Content>
        <FormProvider {...form}>{mode === 'view' ? <ItemView /> : <ItemFields />}</FormProvider>
      </Modal.Content>
      {mode === 'edit' && <Modal.Footer onCancel={requestClose} onConfirm={submit} isLoading={isSaving} />}
    </Modal>
  )
}
```

## Behavior rules

- One modal at a time. To change context, switch mode, step or tab inside it. A confirmation over a surface is the one exception.
- Detail with edit opens in view mode; an explicit action enters edit; closing from edit returns to view.
- The footer appears only when there is something to confirm or cancel.
- Header and footer stay put while content loads or scrolls; only the content area scrolls. Loading and errors replace the content, not the frame.
- Closing with unsaved changes asks first. An outside click closes only when nothing is lost.
- Block double submit.
- Reset form, step, selection, mode and address parameters after the exit transition, so the content does not change while it is leaving.
- When editing, reset the form from fresh data, but never overwrite what the person is typing on a background refetch.

## Destructive actions

| Case | Pattern |
|---|---|
| Reversible, low stakes | do it and offer undo |
| Reversible, undo easy to miss | undo plus a visible trace |
| Irreversible or affects others | confirmation naming the record and saying it cannot be undone |
| Irreversible and large | confirmation plus typing the name |

Focus the safe choice. Never claim something is reversible without checking how the system behaves.

## Checklist

- [ ] One schema, derived type, subsets taken from the base
- [ ] Blur validation, errors clear on fix, first invalid field focused
- [ ] Shell has no logic; logic unit has no markup
- [ ] Close and reopen shows a clean state
- [ ] Unsaved changes and double submit handled
- [ ] Focus behavior checked ([accessibility](accessibility.md))
