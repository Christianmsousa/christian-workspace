# Plano de back e front no christian-workspace

Completa o modelo de guias para servir a um projeto de back, de front ou dos dois. São só arquivos de texto e atalhos; não há código de produto. Status: executado, sem commit.

Fonte de verdade: os `.ia/` e `AGENTS.md` dos projetos de back e de front, lidos em 30/12/2026. `memory/` não foi usada como fonte.

## Como ler

| Arquivo | Conteúdo |
|---|---|
| [01-context.md](01-context.md) | Problema, decisão e o que foi lido |
| [02-structure.md](02-structure.md) | Árvore atual de `.ia/` e onde cada coisa mora |
| [03-waves-and-tests.md](03-waves-and-tests.md) | Ondas e verificação |
| [04-deferred-and-decisions.md](04-deferred-and-decisions.md) | O que ficou de fora e as contradições resolvidas |

## Decisões fechadas

| # | Decisão | Motivo |
|---|---|---|
| D1 | Um só `.ia`, com `shared`, `back` e `front` em workflows, agentes, skills e referências | O processo não se duplica |
| D2 | `.claude/skills` com um atalho por skill | O Claude Code não procura skills em subpastas |
| D3 | Um implementador para o back e outro para o front | Cada lado tem o próprio padrão de código |
| D4 | Pastas, arquivos e texto dos guias em inglês; chat e planos no idioma de quem pede | Padrão dos projetos de origem |
| D5 | Sem nome de produto, regra de negócio ou dado pessoal | O modelo vai para outro projeto |
| D6 | Cada plano é uma pasta em `plans/`, com arquivos numerados e este índice | A raiz e a `plans/` ficam limpas |

## Convenções que não mudam

`AGENTS.md` é a porta de entrada, cada regra mora em um lugar só e `.claude` e `.cursor` só apontam para `.ia/`.

## Itens adiados

Estão em [04-deferred-and-decisions.md](04-deferred-and-decisions.md).
