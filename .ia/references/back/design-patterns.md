# Design patterns

**Before writing a flow, check this index.** Catalogue: [Refactoring.Guru](https://refactoring.guru/design-patterns). One case is not a pattern: keep the plain method until the second exists.

**Always read the pattern on Guru before applying it**, even with the example open: the example shows the shape, Guru explains when it fits and when it does not.

| When you are about to write | Think of | Guru | Code |
|---|---|---|---|
| Several checks in one method, and more coming | Chain of Responsibility | [read](https://refactoring.guru/design-patterns/chain-of-responsibility) | [example](patterns/chain-of-responsibility.md) |
| A flow with the same steps as another, differing in one or two | Template Method | [read](https://refactoring.guru/design-patterns/template-method) | [example](patterns/template-method.md) |
| A `switch` by type to pick or build an object | Factory (plain, generic or with context) | [read](https://refactoring.guru/design-patterns/factory-method) | [example](patterns/factory.md) |
| A calculation with a different formula per type | Strategy | [read](https://refactoring.guru/design-patterns/strategy) | [example](patterns/strategy.md) |

If only a value differs by type, put it in the [enum](layers.md#enums): no class at all. Open only the example you need.

## Review

- Is there a second case today?
- Does a new variation add one class and edit none?
- Are the fixed steps impossible to skip (`final`)?
- Is every `switch` by type gone, or only moved?
