# Ondas e testes

## Ondas

| Onda | Tarefa | Arquivos | Pronto quando |
|------|--------|----------|---------------|
| 1 | Referências de front | `references/front/*` | profundidade dos guias de origem, sem nome de produto |
| 1 | Referências de back | `references/back/*` | só o que vale para qualquer linguagem |
| 2 | Separar e criar agentes | `agents/shared`, `back`, `front` | um implementador por lado |
| 2 | Skills | `skills/` | pasta por lado e quando disparar |
| 3 | Workflows, stacks, `.github`, `.claude` e portas de entrada | `workflows/*`, `stacks/*`, `.github/*`, `.claude/*.json`, `AGENTS.md`, `README.md`, `.ia/README.md` | dá para usar só back, só front ou os dois |

As tarefas de uma mesma onda podem rodar em paralelo.

## Testes
`check-links.sh` sem link quebrado; busca por nomes de produto e dados pessoais sem resultado; simular um pedido de tela e um de API e ver se o roteamento leva aos arquivos certos.
