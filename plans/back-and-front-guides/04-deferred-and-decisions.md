# Adiado e decisões

## Adiado
- Skills de terceiros (animação e `break-ui`): as de animação não têm arquivo de licença. Ficam fora.
- Regras de acabamento derivadas de autores externos: entram reescritas, com os termos conferidos.
- Figma, landing page, medidas de tela, impressão: específicas do produto.
- Deploy no CI: depende de cada projeto.

## Contradições do front resolvidas no modelo
| Assunto | Fica valendo |
|---------|--------------|
| Onde criar o service | um hook por domínio |
| Chaves de cache | fábrica por domínio |
| Quando validar | ao sair do campo |
| Texto de ajuda | ícone de informação, sem frase solta |
| Export | sempre nomeado |
| Gerenciador de pacotes | o que o projeto já usa |

## Registro
Spec: não. ADR: não.

Modelos: implementação Sonnet, busca Haiku.
