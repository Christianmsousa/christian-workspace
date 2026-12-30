---
name: pr-description
description: Use when the user asks to create a pull request description, write a PR, or describe the changes of a branch.
---

# Pull request description

Produce a description a reviewer can read before opening the diff. Do not create or update the PR, commit or push unless the user asks for that.

## 1. Collect

Base branch: the one the user names, else the default branch of the repository (check `AGENTS.md`; some projects branch from a development branch).

```bash
git fetch --all --prune
git status --short
git log --oneline origin/<base>..HEAD
git diff --stat origin/<base>...HEAD
git diff origin/<base>...HEAD
```

Uncommitted changes are not part of the PR: say they exist. For a large diff, read it file by file rather than trusting the commit messages.

## 2. Analyze

Answer these from the diff:

- What is the single purpose? If there are several unrelated ones, tell the user and suggest splitting.
- Which modules or areas are touched?
- Is there a new or changed contract (route, payload, event, component props)?
- Is there a breaking change? Who breaks, and what do they have to do?
- Is there a manual step: migration, new environment variable, permission seed, feature flag, deploy order between services?
- Which tests were added, and which scenarios do they cover? Which checks were actually run?
- Is anything left out on purpose?
- Does the diff contain something that should not be there: debug code, secrets, unrelated formatting, generated files?

## 3. Write

Fill the repository template, `.github/PULL_REQUEST_TEMPLATE.md`; keep its headings and checkboxes. If the project has none, create the text with the headings of [this one](../../../../.github/PULL_REQUEST_TEMPLATE.md).

| Section | How to fill |
|---|---|
| Description | the problem and the effect of the change, one bullet per meaningful change |
| Type | mark what applies; hotfix is a fix that goes straight to production |
| Links | only links that exist |
| What changed | tree built from `git diff --name-status origin/<base>...HEAD` (`A` is `+`, `M` and `R` are `!`, `D` is `-`), with draw folders with `├──` and `└──`, the mark in the first column, a few words per file aligned; group generated or repetitive files |
| Pontos importantes | one to three requests for analysis, each naming the file or decision and the doubt: structure, naming, a rule placement, a trade-off. None of "please review the code" |
| Regras de negócio | rules created or changed, as the business says them, not as the code does |
| Dicionário da base | every new or changed column, with meaning and allowed values; "Nenhum" if none |
| Contrato dos endpoints | every new or changed endpoint: fields, request, success and each error, from the code and tests; be detailed, this is what the next person and the next AI read |
| Fluxo | Mermaid with the names from the diff, including the error path; up to about 10 messages; skip it for a change with no flow |
| Endpoints affected | read the routes changed in the diff and search the callers; say "unknown" when you cannot check another repository |
| Environment variables | every new or changed one, with a fake example; flags, permissions and deploy order too |
| Database: before and after | the affected columns and one or two invented rows, before and after; never real data; name the migration |
| Evidence | real output only; never invent a result |

Check a box only for what was actually done.

Language: the description is written in Portuguese; code names stay as they are. No emojis. Do not invent task links or test results.

## Filled example

Invented content; use the shape, never the values.

````markdown
## Descrição

- Pedido já enviado podia ser cancelado, o que liberava o estoque duas vezes.
- Agora o cancelamento exige pedido em aberto e registra quando aconteceu.

## Tipo

- [x] Bug fix

## Links

- Tarefa: <link da PAY-158>

## Regras de negócio

| Regra | Quando vale | O que acontece |
|---|---|---|
| Pedido enviado não cancela | pedido com status `SHIPPED` | recusa com 409 e o estoque não muda |

## Fluxo

```mermaid
sequenceDiagram
  participant Tela as Tela de pedidos
  participant API as OrderController
  participant Core as OrderService
  participant Base as Banco
  Tela->>API: POST /orders/{id}/cancel
  API->>Core: CancelOrder
  alt pedido enviado
    Core-->>Tela: 409 ORDER_ALREADY_SHIPPED
  else pedido em aberto
    Core->>Base: status = CANCELLED
    Core-->>Tela: 200
  end
```

## O que mudou

```diff
  src/orders/
  ├── entrypoint/
! │   └── OrderController          recebe o motivo
  ├── core/
! │   ├── service/OrderService     bloqueia pedido enviado
+ │   └── operation/CancelOrder    novo: o que foi pedido
  └── dataprovider/
-     └── LegacyCancel             removido
```

## Pontos importantes

- Analise a estrutura de pastas: `CancelOrder` ficou em `core/operation`. Faz sentido ali?
- Analise a regra de pedido enviado em `OrderService`: ela deveria estar no domínio?

## Endpoints afetados

| Método e rota | Mudança | Quem consome | Quebra? |
|---|---|---|---|
| POST /orders/{id}/cancel | exige `reason`; 409 se enviado | tela de pedidos | sim, sem `reason` |

## Contrato dos endpoints

`POST /orders/{id}/cancel`: cancela um pedido em aberto. Permissão: `ORDER_CANCEL`.

| Campo | Tipo | Obrigatório | Regra |
|---|---|---|---|
| reason | string | sim | `CUSTOMER_GAVE_UP`, `OUT_OF_STOCK` ou `OTHER` |
| note | string | se `reason` for `OTHER` | até 200 caracteres |

Request:

```json
{
  "reason": "OTHER",
  "note": "Cliente mudou de endereço"
}
```

Resposta `200`:

```json
{
  "id": "4821",
  "status": "CANCELLED",
  "cancelled_at": "2026-03-10T14:05:00Z"
}
```

Erro `400`, campo inválido:

```json
{
  "code": "400",
  "description": "Invalid request",
  "errors": [{ "field": "note", "message": "Describe the reason" }]
}
```

Erro `409`, pedido já enviado:

```json
{
  "code": "ORDER_ALREADY_SHIPPED",
  "description": "The order was already shipped"
}
```

## Variáveis de ambiente

| Variável | Para quê | Exemplo |
|---|---|---|
| ORDERS_CANCEL_WINDOW | prazo para cancelar | 30m |

## Base: antes e depois

```text
Antes:  orders(id, status)                 1 | PAID
Depois: orders(id, status, cancelled_at)   1 | CANCELLED | 2026-03-10
```

## Dicionário da base

| Tabela.coluna | Tipo | Obrigatória | O que significa | Valores |
|---|---|---|---|---|
| orders.cancelled_at | timestamp | não | quando o pedido foi cancelado | vazio se não cancelado |

## Como testar

1. Pré-condição: um pedido enviado.
2. Ação: cancelar.
3. Resultado esperado: 409, estoque igual.

## Evidências

Ainda não executado.
````

## Good and bad bullets

| Bad | Good |
|-----|------|
| Updated OrderService | Block cancellation of shipped orders, which left stock released twice |
| Various fixes | Reject an empty reason with 400 instead of failing with 500 |
| Refactor | Move price calculation to one place; screen and receipt diverged |

Explain the why and the effect. The file list is already in the diff. For a bug fix, say the cause, not only the symptom.

## 4. Deliver

Present the text ready to paste, without wrapping the whole description in a code block. Add, outside it, anything the user should decide first: uncommitted files, mixed purposes, missing tests.

Title, in Portuguese, in the format of the skill [`commit`](../commit/SKILL.md): `[PAY-158] fix(orders): bloqueia cancelamento de pedido enviado`. Writing standard: [`writing`](../../../references/shared/writing.md).
