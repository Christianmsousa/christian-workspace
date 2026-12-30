# Contexto e decisão

## Problema
O workspace tem só o processo. Faltam o front, boa parte do back, o `.github` e a configuração do `.claude`.
Resultado esperado: um só `.ia` que serve a um projeto de back, de front ou com os dois.
Fora do escopo: regras de produto, Figma, mobile.
Não muda: `AGENTS.md` como porta de entrada, um lugar por regra, `.claude` e `.cursor` só apontando.

## Decisão
Um só `.ia`, com `shared`, `back` e `front` em workflows, agentes e referências:
- **shared**: planejar, revisar, escrever, documentar, memória;
- **back** e **front**: agentes, skills e referências próprios, incluindo um implementador para cada lado;
- **stacks** (opcional): o que só vale para uma tecnologia.

Descartado: `.ia-back` e `.ia-front` separados (o processo ficaria duplicado, e `.claude` e `.cursor` apontam para uma pasta só).

## Padrão de referência
O próprio `christian-workspace` para a forma; o `.ia` do projeto de front atual como fonte do conteúdo de front, reescrito sem nomes do produto.

## O que foi lido
Back: `AGENTS.md` e `.ia/` (sem `memory/user` e `memory/active`), `.claude` e `.github`.
Front: `AGENTS.md`, `.claude` e `.ia/`. Os guias longos (prompts grandes, componentes, composição) foram vistos só por títulos: cada um é lido na onda em que for reescrito.
