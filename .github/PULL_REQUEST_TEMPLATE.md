<!-- AI: fill every section from the diff, following the skill pr-description. Keep the headings. -->

## Descrição

<!-- AI: What was asked and why, one bullet per meaningful change. Call out breaking changes. -->

A tarefa: o que foi pedido e por que a mudança foi necessária.

## Tipo

<!-- AI: Mark what applies. Hotfix: a fix that goes straight to production. -->

- [ ] Feature: algo novo (reembolso parcial, tela de pedidos)
- [ ] Bug fix: correção que segue o fluxo normal (cancelamento liberava estoque duas vezes)
- [ ] Hotfix: correção urgente direto em produção (pagamento parado)
- [ ] Refactor: mesmo comportamento, código melhor (cálculo de frete em um lugar só)
- [ ] Performance: mais rápido ou mais leve (índice na busca de pedidos)
- [ ] Docs ou testes: só documentação ou testes (spec da integração)
- [ ] Chore: manutenção (atualizar dependências, pipeline)
- [ ] Release: junção para publicar uma versão (release 1.4.0)

## Links

<!-- AI: Only links that exist. Never invent a task. -->

- Tarefa:
- Spec ou documentação:
- PRs relacionados:

## Regras de negócio

<!-- AI: Rules created or changed by this diff, in plain words, as the business says them. "Nenhuma" if none. -->

| Regra | Quando vale | O que acontece |
|---|---|---|
| | | |

## Fluxo

<!-- AI: A Mermaid diagram when the change has a flow across parts: sequenceDiagram for calls, flowchart for decisions, stateDiagram-v2 for status changes. Show the error path. "Não se aplica" if there is no flow. -->

```mermaid
sequenceDiagram
```

## O que mudou

<!-- AI: Tree from git diff --name-status. A is +, M and R are !, D is -. A few words per file. -->

Árvore dos arquivos alterados, como diff, com o que cada um faz.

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

`+` novo, `!` alterado, `-` removido. Mantenha as pastas em árvore; arquivo sem mudança fica fora.

## Pontos importantes

<!-- AI: One to three things a reviewer should analyze, tied to a file or decision of this diff. No generic items. -->

O que pedimos para analisar:

- Analise 

## Endpoints afetados

<!-- AI: Routes changed in the diff and who calls them. "unknown" when you cannot check another repository. -->

| Método e rota | Mudança | Quem consome | Quebra? |
|---|---|---|---|
| | | | |

Também: eventos, filas e jobs afetados. "Nenhum" se não houver.

## Contrato dos endpoints

<!-- AI: One block for each new or changed endpoint: request, success and each error it can answer, taken from the code and tests. Invented values. "Nenhum" if no contract changed. -->

`MÉTODO /rota`: o que faz. Permissão: quem pode chamar.

| Campo | Tipo | Obrigatório | Regra |
|---|---|---|---|
| | | | |

Request:

```json
{}
```

Resposta `200`:

```json
{}
```

Erros:

```json
{}
```

## Variáveis de ambiente

<!-- AI: Every new or changed one, with a fake value. -->

| Variável | Para quê | Exemplo |
|---|---|---|
| | | |

Nunca um segredo real. Também: feature flag, permissão, ordem de deploy. "Nenhuma" se não houver.

## Base: antes e depois

<!-- AI: Affected columns with one or two invented rows. Never real data. "None" if nothing changes. -->

Só quando muda dado ou estrutura. Migration:

```text
Antes:  orders(id, status)                 1 | PAID
Depois: orders(id, status, cancelled_at)   1 | CANCELLED | 2026-03-10
```

## Dicionário da base

<!-- AI: Only tables and columns created or changed. Meaning comes from the code or the migration; never guess. "Nenhum" if none. -->

| Tabela.coluna | Tipo | Obrigatória | O que significa | Valores |
|---|---|---|---|---|
| | | | | |

## Como testar

<!-- AI: Steps a reviewer can follow. -->

1. Pré-condição:
2. Ação:
3. Resultado esperado:

## Evidências

<!-- AI: Real output only: screenshots, request and response, log. -->

Prints de antes e depois, request e response, ou log. Só quando ajudar.
